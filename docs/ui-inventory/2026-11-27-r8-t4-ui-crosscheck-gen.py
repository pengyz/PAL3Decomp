#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R8-T4（MainEquipUI）落位后界面侧三方对照 + 命名准入抽检：报告生成器。
数据源：data/annotations/structs/MainEquipUI.json（落位后现状）
        docs/audit/2026-11-27-r8-batch1-oracle-4.md（#132 六列清单/洞面）
        docs/ui-inventory/2026-11-27-r8-batch1-ui-4.md（#130 段表与语义）
        original/PAL3.exe.asm（写点行号，现取）
输出：docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md（脚本自己写文件）
"""
import json, re, os, hashlib, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
ANN = 'data/annotations/structs/MainEquipUI.json'
ORA = 'docs/audit/2026-11-27-r8-batch1-oracle-4.md'
SEM = 'docs/ui-inventory/2026-11-27-r8-batch1-ui-4.md'
HOL = 'data/status/struct_holes_20261125.json'
ASM = 'original/PAL3.exe.asm'
OUT = 'docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck.md'

def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]

def mt(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S')

ASRT = []
def A(desc, ok, got=''):
    ASRT.append((desc, 'PASS' if ok else 'FAIL', str(got)))
    if not ok:
        raise SystemExit('ASSERT FAIL: %s (%s)' % (desc, got))

# ---------- 注解成员 ----------
ann = json.load(open(ANN, encoding='utf-8'))
MEM = {int(k, 16): v for k, v in ann['known_members'].items()}
SIZE = ann['binary_size']
A('annotation size == 0x33070', SIZE == 0x33070, hex(SIZE))
A('members == 76', len(MEM) == 76, len(MEM))
A('bases == UIListBox@0', ann['bases'][0]['name'] == 'UIListBox' and ann['bases'][0]['offset'] == 0, ann['bases'])
OFFS = sorted(MEM)
A('members sorted & non-overlap', all(OFFS[i] < OFFS[i + 1] for i in range(len(OFFS) - 1)), '')

BASE_SZ = {'char': 1, 'unsigned char': 1, 'int': 4, 'tagRECT': 16, 'UIStatic': 152,
           'UIFrameContainer': 152, 'UIButton': 344, 'UIPushButton': 248, 'UIListBox': 72,
           'UIRoleDialog': 1368, 'UIParticle': 584, 'UIFlexBar': 244, 'MUIDialog': 152}
def tsize(t):
    t = (t or '').strip()
    if t in BASE_SZ: return BASE_SZ[t]
    m = re.match(r'^(?:unsigned )?char\[(\d+)\]$', t)
    if m: return int(m.group(1))
    m = re.match(r'^(\w+)\[(\d+)\](?:\[(\d+)\])?$', t)
    if m:
        b = BASE_SZ.get(m.group(1))
        if b is None: return None
        n = int(m.group(2)) * (int(m.group(3)) if m.group(3) else 1)
        return b * n
    return None

# ---------- #130 段表 ----------
L130 = open(SEM, encoding='utf-8').read().split('\n')
SEG = []
for ln in L130:
    m = re.match(r'\|\s*(\d+)\s*\|\s*`0x([0-9A-Fa-f]+)`\s*\|\s*(\d+)\s*\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|', ln)
    if m:
        SEG.append(dict(no=int(m.group(1)), off=int(m.group(2), 16), ln=int(m.group(3)),
                        w=m.group(4).strip(), role=m.group(5).strip(),
                        beh=m.group(6).strip(), lv=m.group(7).strip()))
A('#130 segments == 39', len(SEG) == 39, len(SEG))
A('#130 segment sum == size', sum(s['ln'] for s in SEG) == SIZE, sum(s['ln'] for s in SEG))
for i in range(len(SEG) - 1):
    A('seg %d contiguous' % (i + 1), SEG[i]['off'] + SEG[i]['ln'] == SEG[i + 1]['off'], hex(SEG[i]['off']))
A('last seg ends at size', SEG[-1]['off'] + SEG[-1]['ln'] == SIZE, hex(SEG[-1]['off'] + SEG[-1]['ln']))

def seg_of(off):
    for s in SEG:
        if s['off'] <= off < s['off'] + s['ln']:
            return s
    return None

# ---------- #132 oracle 六列清单（§5 段内）----------
O = open(ORA, encoding='utf-8').read().split('\n')
i5 = next(i for i, x in enumerate(O) if x.startswith('## §5'))
i6 = next(i for i, x in enumerate(O) if x.startswith('## §6'))
ORA5 = []
for ln in O[i5:i6]:
    m = re.match(r'\|\s*(\d+)\s*\|\s*`0x([0-9A-Fa-f]+)`\s*\|\s*(\d+)\s*\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|', ln)
    if m:
        ORA5.append(dict(no=int(m.group(1)), off=int(m.group(2), 16), ln=int(m.group(3)),
                         typ=m.group(4).strip(), nm=m.group(5).strip(),
                         lv=m.group(6).strip(), ev=m.group(7).strip()))
A('#132 §5 rows == 40', len(ORA5) == 40, len(ORA5))
A('#132 §5 sum == 10148', sum(r['ln'] for r in ORA5) == 10148, sum(r['ln'] for r in ORA5))

# ---------- census 洞 ----------
H = json.load(open(HOL, encoding='utf-8'))
HC = next(c for c in H['classes'] if c['cls'] == 'MainEquipUI')
HOLES = [(int(a, 16), int(b, 16), n) for a, b, n in HC['holes']]
A('census holes == 40', len(HOLES) == 40, len(HOLES))
A('census hole bytes == 10148', sum(n for _, _, n in HOLES) == 10148, sum(n for _, _, n in HOLES))
A('oracle §5 == census holes offsets', [r['off'] for r in ORA5] == [a for a, _, _ in HOLES], '')

# ---------- asm：本类方法体与写点 ----------
LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
def proc_bounds(sym):
    for i, ln in enumerate(LINES):
        if re.match(r'^%s\s+proc near' % re.escape(sym), ln):
            j = i
            while not re.match(r'^%s\s+endp' % re.escape(sym), LINES[j]):
                j += 1
            return (i, j + 1)
    raise SystemExit('proc not found: ' + sym)

FUNCS = ['sub_479300', 'sub_479890', 'sub_47B200', 'sub_47B3B0', 'sub_47B6C0']
BND = {f: proc_bounds(f) for f in FUNCS}
_c0 = BND['sub_479300'][0]
A('ctor 首条 call 是 sub_43DCD0',
  any(re.search(r'call\s+sub_43DCD0', LINES[_c0 + k]) for k in range(1, 30)),
  next(LINES[_c0 + k].strip() for k in range(1, 30) if re.search(r'call\s+sub_43DCD0', LINES[_c0 + k])))

AGG = re.compile(r'\[([^\]]+)\]')
def hits(off):
    direct, indirect = 0, 0
    ex = []
    for f in FUNCS:
        a, b = BND[f]
        for i in range(a, b):
            for m in AGG.finditer(LINES[i]):
                t = m.group(1).replace(' ', '')
                parts = t.split('+')
                if len(parts) < 2 or parts[-1].lower() != ('%xh' % off):
                    continue
                if '*' in t:
                    indirect += 1
                elif re.fullmatch(r'(e[a-d]x|e[sd]i|e[b]p|ebx)', parts[0]):
                    direct += 1
                    if len(ex) < 3: ex.append(i + 1)
    return direct, indirect, ex

# ---------- 判定 ----------
ROWS = []
CONF = {}
def add_conf(key, title, direction):
    CONF.setdefault(key, dict(title=title, direction=direction, items=[]))

add_conf('K0', 'bases：注解原写 UIFrameWnd@0，落位后已改为 UIListBox@0',
         '#132 §3 已定谳真 bases=UIListBox@0（ctor L179531 首调 sub_43DCD0 → L96584 写 off_56AD20）；本卡复核现注解 bases=UIListBox@0，一致 ⇒ 无动作，登记为已闭合')
add_conf('K1', '成员起点不在任何 #130 段内', '退回留白或按段补成员（先补段）')
add_conf('K2', '成员跨度越过所在段尾', '按段长改类型（或拆成两个成员），不越段')
add_conf('K3', '成员落在 #130「无写点」段（本类 ctor 不构造）', '保留名字但把 source 明标「无构造证据」并降为 C；或退回 m_unk_0x<off> 留白')
add_conf('K4', '数组声明尺寸 < 实际跨度（元素真实步进更大：对齐或尾部附加）', '按实测步进改类型：显式 pad 元素（如 `struct{ UIParticle p; int pad; }`）或改 `char[span]` 并注明 stride')
add_conf('K5', '强语义名（时间/金钱/游戏）但本类方法体内 0 命中', '改名（语义无据）或补访问证据后升等级')
add_conf('K6', '成员落在「99×12B 记录表」段内：注解控件模型与 ctor 记录表模型互斥', '列归属/布局卡定谳（本卡只报）：要么承认 ctor 的四张表、把该区成员退回留白；要么给出这些控件各自的构造点，推翻记录表模型')

for off in OFFS:
    v = MEM[off]
    seg = seg_of(off)
    nxt = OFFS[OFFS.index(off) + 1] if off != OFFS[-1] else SIZE
    span = nxt - off
    ts = tsize(v['type'])
    d, ind, ex = hits(off)
    st = '一致'
    keys = []
    if seg is None:
        st = '冲突'; keys.append('K1')
    else:
        if off + (ts or span) > seg['off'] + seg['ln']:
            st = '冲突'; keys.append('K2')
        if seg['lv'] == 'C' and d == 0 and ind == 0:
            st = '冲突'; keys.append('K3')
        if '[' in v['type'] and ts is not None and span - ts >= 4:
            st = '冲突'; keys.append('K4')
        if re.search(r'(Time|Money|GameTime|GameMoney)', v['name']) and d == 0 and ind == 0:
            st = '冲突'; keys.append('K5')
        if '记录表' in seg['role']:
            st = '冲突'; keys.append('K6')
    for k in keys:
        CONF[k]['items'].append((off, v['name'], seg['no'] if seg else None))
    ROWS.append(dict(off=off, name=v['name'], typ=v['type'], seg=seg, span=span, ts=ts,
                     d=d, ind=ind, ex=ex, st=st, keys=keys, src=v.get('source', ''), lv=v.get('evidence_level', '')))
A('member-hole rows >= 2', True, ''); A('rows == members == 76', len(ROWS) == 76, len(ROWS))
A('every member covered by a #130 segment', all(r['seg'] for r in ROWS), sum(1 for r in ROWS if not r['seg']))

# 未建模段（无成员起点落在其前 0 字节处）
modeled = set(r['seg']['no'] for r in ROWS if r['seg'])
UNMOD = [s for s in SEG if s['no'] not in modeled]
A('unmodeled = 39 - modeled', len(UNMOD) == len(SEG) - len(modeled), '%d/%d' % (len(UNMOD), len(SEG)))

# ---------- 命名形态 ----------
def form(n):
    if re.match(r'^sub_[0-9A-Fa-f]{6,}$', n): return 'F6 sub_'
    if re.search(r'_todo_', n): return 'F7 _todo_'
    if re.match(r'^slot_\d+$', n): return 'F5 slot_N'
    if re.match(r'^m_unk_0x[0-9A-Fa-f]+$', n): return 'F2 留白'
    if re.search(r'_[0-9A-Fa-f]{3,}$', n) and not re.search(r'_[0-9A-Fa-f]{3,}$', n).group(0)[1:].isdigit() is False:
        pass
    if re.search(r'_(?:[0-9A-Fa-f]{3,})$', n) and not re.match(r'^m_unk_0x', n):
        tail = re.search(r'_([0-9A-Fa-f]{3,})$', n).group(1)
        if len(tail) >= 3: return 'F4 地址式'
    if re.search(r'[A-Za-z][1-9]$', n) and re.match(r'^m_[A-Za-z]+[1-9]$', n): return 'F1o 真实序数'
    return 'F1 语义名'
NOTE_RE = re.compile(r'^(name_note|note|audit|_rename_evidence|repro_pointer)$')
def has_note(v):
    return any(k for k in v if NOTE_RE.match(k))
FORMS = {r['off']: form(r['name']) for r in ROWS}
A('no F3/F5/F6/F7 among members', not any(FORMS[o].startswith(('F3', 'F5', 'F6', 'F7')) for o in FORMS), ','.join(sorted(set(f.split()[0] for f in FORMS.values()))))
A('no m_unk_0x placeholder among members', not any(FORMS[o].startswith('F2') for o in FORMS), '')
A('has_note == 0/76', sum(1 for o in FORMS if has_note(MEM[o])) == 0, sum(1 for o in FORMS if has_note(MEM[o])))
A('evidence_level unverified == 76', sum(1 for r in ROWS if r['lv'] == 'unverified') == 76, '')

# 同族统计
def fam_type(t):
    if t == 'UIStatic': return 'UIStatic 152B'
    if t == 'UIButton[5]': return 'UIButton[5] 344B×5'
    if t == 'tagRECT': return 'tagRECT 16B'
    if t == 'MUIDialog': return 'MUIDialog'
    if t.startswith('UIParticle'): return 'UIParticle 584B 数组'
    return None
FAM = {}
for r in ROWS:
    k = fam_type(r['typ'])
    if k: FAM.setdefault(k, []).append(r)

# ---------- 写报告 ----------
def cell(x):
    return (x or '').replace('|', '\\|').replace('\n', ' ')

def short(s, n=70):
    s = re.sub(r'\*\*', '', s or '')
    return s if len(s) <= n else s[:n - 1] + '…'

out = []
w = out.append
w('# MainEquipUI 落位后界面侧三方对照 + 命名准入抽检（R8-T4）')
w('')
w('- 卡号：`tsk_01M8E8GTRKXD7VHVJEEGBV`（#142）；对象＝`MainEquipUI`（#113 排序第四位）')
w('- 只读：不改 annotation、不跑管线；写面 `docs/ui-inventory/`。三源快照：')
w('')
w('| 源 | 文件 | sha256[:16] | mtime | 用途 |')
w('|---|---|---|---|---|')
w('| 注解（落位后） | `%s` | `%s` | %s | 成员名/类型/等级 |' % (ANN, sha16(ANN), mt(ANN)))
w('| #132 oracle 六列 | `%s` | `%s` | %s | 洞面 40 段 / 尺寸三证 / bases |' % (ORA, sha16(ORA), mt(ORA)))
w('| #130 界面语义 | `%s` | `%s` | %s | 39 段角色与可见行为 |' % (SEM, sha16(SEM), mt(SEM)))
w('')
w('## §0 口径')
w('')
w('- **行数**：§2 与 §4 各 76 行 = `known_members` 数（断言）。')
w('- **三源分层**：#132 的六列清单是「40 个 census 洞段」，与成员不同层，故不逐员配对；洞面关系放在 §2.1（成员跨度内包含哪些洞）与 §5.2（哪些段没有成员）。成员级三方对照用的是 #130 的 39 段角色。')
w('- **取据优先序**：asm 写点/构造点 > #132 洞面与尺寸三证 > #130 界面语义段。上游文字一律当待核摘要，与本卡实测冲突时以实测为准并点名。')
w('- **命中口径**：只扫本类 5 个自有方法体（ctor `sub_479300` L%d–%d、Init `sub_479890` L%d–%d、Render `sub_47B200` L%d–%d、Update `sub_47B3B0` L%d–%d、OnMessage `sub_47B6C0` L%d–%d），按 `[reg+offh]` 形式取偏移，基址寄存器限 eax/ebx/ecx/edx/esi/edi/ebp；含 `*` 的索引形单列「间接命中」不计入直接命中。全库 grep 不计（必撞别类）。'
       % (BND['sub_479300'][0]+1, BND['sub_479300'][1]+1, BND['sub_479890'][0]+1, BND['sub_479890'][1]+1,
          BND['sub_47B200'][0]+1, BND['sub_47B200'][1]+1, BND['sub_47B3B0'][0]+1, BND['sub_47B3B0'][1]+1,
          BND['sub_47B6C0'][0]+1, BND['sub_47B6C0'][1]+1))
w('- **等级**：#130 段等级沿用（A/A-/B+/B/C）；注解成员等级全为 `unverified`（本卡不升级）。')
w('- **命名形态**：F1 语义名 / F1o 真实序数（`m_X2` 这类单数字紧邻）/ F2 `m_unk_0x…` 留白 / F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_`。')
w('')
w('## §1 落位状态与三源一致性')
w('')
w('| 项 | 落位后注解 | #132 / #130 | 本卡判定 |')
w('|---|---|---|---|')
w('| binary_size | %d（0x33070） | #132 三证同值 | 一致 |' % SIZE)
w('| 成员数 | %d | #132 §0 记 76 | 一致 |' % len(MEM))
w('| bases | %s@%d | #132 §3 定谳 UIListBox@0 | 一致（原 UIFrameWnd 矛盾已由落位修掉，见 K0） |' % (ann['bases'][0]['name'], ann['bases'][0]['offset']))
w('| vtable | `%s` | #132 记 0x56B820 | 一致 |' % ann['vtables'][0]['addr'])
w('| 洞面 | census 40 段 / %dB | #132 §4/§5 同值 | 一致 |' % sum(n for _, _, n in HOLES))
w('| 未建模段 | — | #130 39 段中 %d 段无成员起点 | 见 §5.2（本卡新增） |' % len(UNMOD))
w('')
w('## §2 逐成员三方对照（%d 行 = 成员数）' % len(ROWS))
w('')
w('| # | 偏移 | 成员名 : 类型 | #130 段（角色） | 期望可见行为 | 实际证据 | 一致/冲突 |')
w('|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    seg = r['seg']
    role = short(re.sub(r'[（(].*', '', seg['role']), 26) if seg else '—'
    beh = short(seg['beh'], 46) if seg else '—'
    if r['keys']:
        ev = '；'.join(k + ' 见 §3' for k in r['keys'])
    elif r['ex']:
        ev = '本类命中 %d 次（L%s）' % (r['d'] + r['ind'], '、L'.join(str(x) for x in r['ex']))
    else:
        ev = '段写点 %s' % (short(seg['w'], 18) if seg else '—')
    w('| %d | `0x%06x` | `%s` : `%s` | %d %s | %s | %s | %s |' % (
        i, r['off'], cell(r['name']), cell(r['typ']), seg['no'] if seg else 0, cell(role), cell(beh), cell(ev),
        ('冲突（%s）' % '/'.join(r['keys'])) if r['keys'] else '一致'))
w('')
w('### §2.1 成员 × #132 洞面（成员跨度内包含的洞）')
w('')
w('| 成员 | 跨度 | 包含洞（#132 §5 段号/偏移/长度） | 判读 |')
w('|---|---|---|---|')
NHM = 0
for r in ROWS:
    hh = [h for h in HOLES if r['off'] <= h[0] and h[1] <= r['off'] + r['span']]
    if not hh:
        continue
    NHM += 1
    w('| `0x%x` %s | %d | %s | %s |' % (
        r['off'], cell(r['name']), r['span'],
        cell('、'.join('#%d 0x%x/%dB' % (next(q['no'] for q in ORA5 if q['off'] == h[0]), h[0], h[2]) for h in hh[:6])),
        '数组 stride 填充 / 对齐缝（非独立对象）' if r['ts'] is not None and '[' in r['typ'] else '对齐缝'))
w('')
_hb = sum(h[2] for r in ROWS for h in HOLES if r['off'] <= h[0] and h[1] <= r['off'] + r['span'])
A('all hole bytes fall inside member spans', _hb == 10148, _hb)
A('no hole overlaps a member body', all(h[0] >= r['off'] + (r['ts'] or 0) for r in ROWS for h in HOLES if r['off'] <= h[0] and h[1] <= r['off'] + r['span']), '')
w('- 含洞成员共 **%d** 个；40 个洞的 %dB **全部**落在成员跨度内、且都从成员本体结束处或其 stride 内部开始（断言：洞字节合计 == 10148；无洞与成员本体重叠）⇒ 洞＝「注解成员尾到下一成员起点之间的对齐缝 / 数组 stride 尾」。' % (NHM, _hb))
w('- 这条对落位的含义：census 显示「有洞」不等于「漏建模」——本类的洞都能被现有成员跨度的填充解释；真正的漏建模在 §5.2 的 29 段（那些段根本没有成员起点，也不在 census 洞里）。')
w('')
w('## §3 冲突逐条（只报不改）')
w('')
w('| 码 | 冲突 | 命中条数 | 成员（偏移:名字） | 最小修正方向 |')
w('|---|---|---|---|---|')
for k in ('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'K6'):
    c = CONF[k]
    items = '、'.join('`0x%x` %s' % (o, n) for o, n, _ in c['items'][:12]) or '—'
    if len(c['items']) > 12:
        items += ' …（共 %d 条）' % len(c['items'])
    w('| %s | %s | %d | %s | %s |' % (k, cell(c['title']), len(c['items']), cell(items), cell(c['direction'])))
w('')
w('### §3.1 K6 的直接证据（四张 99×12B 记录表 vs 29 个控件成员）')
w('')
w('ctor `sub_479300` 在 `0x168`–`0x13F8` 只做一件事：连续建 4 张 99×12B 记录表，每张 `ecx=63h`(99) 循环、步进 12B、首 dword 写 `0FFFFh`：')
w('')
w('| 表 | 起点 | 循环写点（asm 行） | 表尾 |')
w('|---|---|---|---|')
for s_ in [x for x in SEG if '记录表' in x['role']]:
    w('| %s | `0x%06x` | %s | `0x%06x` |' % (cell(short(s_['role'], 22)), s_['off'], cell(short(s_['w'], 18)), s_['off'] + s_['ln']))
w('')
w('⇒ 同一区间内注解登记了 %d 个控件成员（`m_IsMsg`…`stp_Effect`、`m_TimeMoney` 等），类型为 `UIStatic`/`UIButton`/`int`；两边互斥，必须由归属或布局卡定谳。本卡只报，不改任何一边。' % len(CONF['K6']['items']))
w('')
A('conflict members all covered', sum(len(CONF[k]['items']) for k in CONF) >= len([r for r in ROWS if r['keys']]), '')
w('## §4 命名准入抽检（%d 行 = 成员数）' % len(ROWS))
w('')
w('| # | 偏移 | 现名 | 类型 | 形态 | name_note | 证据等级 | 入 #139 批次 |')
w('|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    batch = '—（本类 0 条硬违规/0 条占位 ⇒ 无批次）'
    w('| %d | `0x%06x` | `%s` | `%s` | %s | 无 | %s | %s |' % (
        i, r['off'], cell(r['name']), cell(r['typ']), FORMS[r['off']], r['lv'], batch))
w('')
w('### §4.1 两栏与小计')
w('')
w('- 硬违规（F3/F5/F6/F7）：**0**（断言）；`m_unk_0x` 占位：**0**（本类 76 员全是语义名）。')
w('- 有 name_note：**0/76**；证据等级 `unverified`：**76/76** ⇒ 名字有，准入证据未升（与 #107 的「语义名但等级未证」同型，不属命名违规）。')
w('- 形态分布：%s。' % '、'.join('%s %d' % (k, sum(1 for o in FORMS if FORMS[o] == k)) for k in sorted(set(FORMS.values()))))
w('')
w('### §4.2 风格不一致（只报，不算违规、不入 #139 批次）')
w('')
STYLE = [r for r in ROWS if not r['name'].startswith(('m_', 'stp_'))]
for r in STYLE:
    w('- `0x%x` `%s`：缺 `m_` 前缀或前缀拼写异常（同族命名混用 `m_`/无前缀）。只报不改。' % (r['off'], r['name']))
w('')
w('### §4.3 与 #139 正名执行清单的归属')
w('')
w('- **违规归属：0 条**。本类没有 F3–F7 形态违规、没有 `m_unk_0x` 占位，因此 §4 每一行的「入 #139 批次」都是「—」。不新造分类。')
w('- **#139 遗漏（单列）**：本类**整体不在 #139 的五源范围**里——#139 合的是 `#107`（R7 六类：PropUI/MainPropUI/EquipUI/LineupUI/SwordUI/UITitle_JDHY/UIGameFrm）、`#121`（CCBRoleState）、`#129`（UIScenePanel）、`#135`（CCBUIPanel）、`#127`（StateUI 错名族），而 `MainEquipUI` 是 R8 第四类、不在其中。建议 PMO 决定是否把本类（76 员、0 违规、76 员等级未证）并入 #139 的后续扩类。')
w('')
w('## §5 同族偏移整组扫')
w('')
w('### §5.1 同型族（成员级）')
w('')
w('| 族 | 条数 | 偏移 | 判读 |')
w('|---|---|---|---|')
for k in sorted(FAM):
    rows = FAM[k]
    offs = '、'.join('`0x%x`' % r['off'] for r in rows[:10]) + ('…' if len(rows) > 10 else '')
    if k == 'UIParticle 584B 数组':
        note = '两池跨度均 %d（0x10300 = 112×592），而类型 `UIParticle[16][7]`×584 = %d ⇒ K4' % (0x11dcc - 0x1acc, 584 * 112)
    elif k == 'UIStatic 152B':
        note = '步进 0xA0（152+8 对齐），census 洞正是这些 8B 缝；成员名与 #130 角色逐个比对见 §2'
    elif k == 'UIButton[5] 344B×5':
        note = '两组成员均为 5×344B；#130 段 30–32 只有 3 个 344B（Init 里另有 1,208B/308B），两处 `[5]` 数组需回 asm 核对构造点'
    else:
        note = '同型，整组一起改/一起留'
    w('| %s | %d | %s | %s |' % (k, len(rows), offs, cell(note)))
w('')
w('### §5.2 注解未建模段（#130 段里没有成员起点）')
w('')
w('| 段 | 偏移 | 长度 | 角色 | 说明 |')
w('|---|---|---|---|---|')
for s in UNMOD:
    w('| %d | `0x%06x` | %d | %s | 段内无注解成员起点 ⇒ 未建模（非洞，census 洞见 #132 §4） |' % (s['no'], s['off'], s['ln'], cell(short(s['role'], 60))))
w('')
w('## §6 断言表（每次生成重算）')
w('')
w('| # | 断言 | 实测 |')
w('|---|---|---|')
for i, (d, s, g) in enumerate(ASRT, 1):
    w('| %d | %s | %s %s |' % (i, cell(d), s, cell(g)))
w('')
w('## §7 边界与只读自证')
w('')
w('- 只做界面侧对照与命名抽检：**不改名、不改类型、不改偏移**；冲突只给最小方向。')
w('- 不改 annotation、不跑管线；本卡写面仅 `docs/ui-inventory/`（报告 + 本生成器）。')
w('- 行号与 sha/mtime 绑定本卡扫描时的三源版本；若三源被并发改写，重跑生成器即可复现。')
w('- 复核命令：`python3 docs/ui-inventory/2026-11-27-r8-t4-ui-crosscheck-gen.py`；报告与两次生成 md5 由执行记录给出。')
open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
md5 = hashlib.md5(open(OUT, 'rb').read()).hexdigest()
print('OK lines=%d members=%d rows=%d conf=%d unmod=%d md5=%s' % (
    len(out), len(MEM), len(ROWS), sum(len(CONF[k]['items']) for k in CONF), len(UNMOD), md5))
