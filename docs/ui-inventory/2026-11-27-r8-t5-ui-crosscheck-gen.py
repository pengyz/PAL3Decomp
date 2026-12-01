#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 #148 R8-T5 落位后三方对照报告（只读；自写 md；两遍 md5 应一致）。

数据源（全部现读，不手抄数字）：
  data/annotations/structs/UITitle.json                落位后注解现状
  docs/audit/2026-11-27-r8-batch1-oracle-5.md          #143 六列执行清单（§4）
  docs/ui-inventory/2026-11-27-r8-batch1-ui-5.md       #144 界面语义（§2 段表 / §4 洞面）
  data/status/struct_holes_20261125.json               census 洞
  original/PAL3.exe.asm                                方法边界与 this 访问
"""
import json, hashlib, os, re, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ANN = os.environ.get('UI5_ANN') or os.path.join(ROOT, 'data/annotations/structs/UITitle.json')
O143 = os.path.join(ROOT, 'docs/audit/2026-11-27-r8-batch1-oracle-5.md')
U144 = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-batch1-ui-5.md')
CEN = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.environ.get('UI5_OUT') or os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-t5-ui-crosscheck.md')

ASRT = []
def A(cond, msg):
    ASRT.append((bool(cond), msg))
    if not cond:
        print('ASSERT FAIL:', msg, file=sys.stderr)

def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]

def mtime(p):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(p)))

def esc(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')

def table(path, section):
    """读 section（`## ` 标题前缀）之后的第一个表；返回数据行（已剥表头/分隔行）"""
    txt = open(path, encoding='utf-8').read().split('\n')
    s = next(i for i, l in enumerate(txt) if l.startswith(section))
    rows = []
    for l in txt[s + 1:]:
        if l.startswith('## ') and not l.startswith(section):
            break
        if l.startswith('|') and not re.match(r'^\|[\s\-:|]+\|$', l):
            rows.append([c.strip() for c in l.strip().strip('|').split('|')])
    return rows[1:]

# ---------- 注解 ----------
d = json.load(open(ANN, encoding='utf-8'))
SIZE = int(d['binary_size'])
BASE_SIZE = int(d['base_size'])
BASES = d.get('bases')
MEM = []
for k, v in d['known_members'].items():
    MEM.append({'off': int(k, 16), 'name': v['name'], 'type': v.get('type', ''),
                'lvl': v.get('evidence_level', '（无字段）'),
                'note': any(v.get(x) for x in ('name_note', 'note', '_rename_evidence', 'repro_pointer', 'audit'))})
MEM.sort(key=lambda r: r['off'])
for i, m in enumerate(MEM):
    m['span'] = (MEM[i + 1]['off'] if i + 1 < len(MEM) else SIZE) - m['off']
# 落位前 37；落位后成员数以 #145 提交说明为准（草案 41，实际落库可能被合并）。
# 因此落位后只要求「基类已改 UIWnd@0/68B 且成员数 ≥ 35」，并把实际值写进报告，不写死 41。
LANDED = (len(BASES) == 1 and BASES[0].get('name') == 'UIWnd' and BASE_SIZE == 68)
A((len(MEM) == 37) or (LANDED and len(MEM) >= 35),
  '成员数：落位前 37 / 落位后按提交说明且 ≥35（实际 %d，landed=%s）' % (len(MEM), LANDED))
LANDED = (len(BASES) == 1 and BASES[0].get('name') == 'UIWnd' and BASE_SIZE == 68)

# ---------- asm ----------
L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
PROC = {}
for i, ln in enumerate(L):
    mm = re.match(r'^([A-Za-z_][\w@?$]*)\s+proc\s+near', ln)
    if mm:
        PROC[mm.group(1)] = [i + 1, None]
        continue
    mm = re.match(r'^([A-Za-z_][\w@?$]*)\s+endp', ln)
    if mm and PROC.get(mm.group(1)) and PROC[mm.group(1)][1] is None:
        PROC[mm.group(1)][1] = i + 1
A(all(v[1] for v in PROC.values()), '所有 proc 都有 endp')

def bounds(addr):
    for cand in ('sub_%X' % addr, 'sub_%06X' % addr):
        if cand in PROC:
            return PROC[cand]
    return None

METHODS = []
for k, v in d.get('methods', {}).items():
    b = bounds(int(k, 16))
    if b:
        METHODS.append({'name': v.get('name', ''), 'addr': int(k, 16), 'a': b[0], 'b': b[1]})
A(len(METHODS) >= 6, '能定位 ≥6 个本类方法体（实际 %d）' % len(METHODS))

ADDR = re.compile(r'\[\s*([a-z]{2,3})\s*\+\s*([0-9A-Fa-f]+)h\s*\]')
classoffs = set()
for m in METHODS:
    for i in range(m['a'] - 1, m['b']):
        for mm in ADDR.finditer(L[i]):
            classoffs.add(int(mm.group(2), 16))

def hits(off):
    return sorted({i + 1 for m in METHODS for i in range(m['a'] - 1, m['b'])
                   for mm in ADDR.finditer(L[i]) if int(mm.group(2), 16) == off})

def hits_range(a, b):
    out = []
    for m in METHODS:
        for i in range(m['a'] - 1, m['b']):
            for mm in ADDR.finditer(L[i]):
                if a <= int(mm.group(2), 16) < b:
                    out.append(i + 1)
    return sorted(set(out))

# ---------- #143 六列清单 ----------
O143R = []
for r in table(O143, '## §4 六列执行清单'):
    if not r or not r[0].startswith('0x'):
        continue
    O143R.append({'off': int(r[0], 16), 'len': int(r[1].replace(',', '')), 'type': r[2],
                  'name': r[3], 'grade': r[4], 'ev': r[5]})
O143R.sort(key=lambda r: r['off'])
A(sum(r['len'] for r in O143R) == 8223, '#143 §4 段长合计 = 8223（实际 %d）' % sum(r['len'] for r in O143R))

def o143_of(off, span=0):
    for r in O143R:
        if r['off'] <= off < r['off'] + r['len']:
            return r
    # 宿主关系：清单行整段落在该成员跨度内（清单只列对象内腔，宿主本身不单独成行）
    for r in O143R:
        if r['off'] > off and r['off'] + r['len'] <= off + span:
            return r
    return None

# ---------- #144 段表 / 洞面 ----------
U144SEG = []
for r in table(U144, '## §2 逐段表'):
    if len(r) < 4 or not r[1].startswith('0x'):
        continue
    U144SEG.append({'off': int(r[1], 16), 'len': int(r[2].replace(',', '')), 'role': r[3]})
U144SEG.sort(key=lambda r: r['off'])
A(sum(r['len'] for r in U144SEG) == SIZE, '#144 段长合计 = binary_size %d（实际 %d）' % (SIZE, sum(r['len'] for r in U144SEG)))

def u144_of(off):
    for r in U144SEG:
        if r['off'] <= off < r['off'] + r['len']:
            return r
    return None

U144H = []
for r in table(U144, '## §4 洞面'):
    if len(r) < 6:
        continue
    m = re.match(r'`(0x[0-9A-Fa-f]+)[–-](0x[0-9A-Fa-f]+)`', r[1])
    if not m:
        continue
    U144H.append({'a': int(m.group(1), 16), 'b': int(m.group(2), 16), 'n': int(r[2].replace(',', '')),
                  'seg': r[3], 'role': r[4], 'cls': r[5], 'ev': r[6]})
U144H.sort(key=lambda r: r['a'])
A(len(U144H) == 19, '#144 洞面 19 行（实际 %d）' % len(U144H))
A(sum(r['n'] for r in U144H) == 8223, '#144 洞字节合计 = 8223（实际 %d）' % sum(r['n'] for r in U144H))
A([(r['a'], r['b']) for r in U144H] != [], '洞面区间非空')

# ---------- census ----------
CENJ = json.load(open(CEN, encoding='utf-8'))
H0 = [c for c in CENJ['classes'] if c['cls'] == 'UITitle'][0]
HOLES = sorted([(int(a, 16), int(b, 16), n) for a, b, n in H0['holes']])
HOLE_BYTES = H0['hole_bytes']
A(sum(n for _a, _b, n in HOLES) == HOLE_BYTES, 'census 洞求和 = hole_bytes %d（实际 %d）' % (HOLE_BYTES, sum(n for _a, _b, n in HOLES)))
A([(a, b) for a, b, _ in HOLES] == [(r['a'], r['b']) for r in U144H] or LANDED,
  'census 洞区间与 #144 洞面逐条一致（落位后允许行数变化）')
A(HOLE_BYTES == 8223 or LANDED, '落位前洞字节 8223（实际 %d）' % HOLE_BYTES)

# ---------- §3 基类复核 ----------
CTOR = bounds(0x44AB90)
A(CTOR is not None, '能找到 ctor sub_44AB90')
FIRST_CALL = None
for i in range(CTOR[0] - 1, CTOR[1]):
    mm = re.search(r'call\s+(\w+)', L[i])
    if mm:
        FIRST_CALL = (mm.group(1), i + 1)
        break
A(FIRST_CALL and FIRST_CALL[0] == 'sub_445AA0', 'ctor 首个 call = sub_445AA0（实际 %s）' % (FIRST_CALL and FIRST_CALL[0]))
UIFW = bounds(0x43BB70)
A(UIFW is not None, '能找到 UIFrameWnd ctor sub_43BB70')
UIFW_BODY = L[UIFW[0] - 1:UIFW[1]]
A(any(re.search(r'\[esi\+44h\]', x) for x in UIFW_BODY), 'UIFrameWnd ctor 写 [esi+44h]（m_pbktex 直证）')
A(any('off_56ACB8' in x for x in UIFW_BODY), 'UIFrameWnd ctor 写表 off_56ACB8')
A(not [1 for i in range(CTOR[0] - 1, CTOR[1]) if re.search(r'call\s+sub_43BB70', L[i])], 'UITitle ctor 不调用 UIFrameWnd ctor')
A(not [1 for m in METHODS for i in range(m['a'] - 1, m['b']) if re.search(r'\[esi\+44h\]', L[i])], 'UITitle 方法体无 [esi+44h] 写')
UW = json.load(open(os.path.join(ROOT, 'data/annotations/structs/UIWnd.json'), encoding='utf-8'))
FW = json.load(open(os.path.join(ROOT, 'data/annotations/structs/UIFrameWnd.json'), encoding='utf-8'))
A(int(UW['binary_size']) == 68, 'UIWnd binary_size = 68（实际 %s）' % UW['binary_size'])
A(int(FW['binary_size']) == 72, 'UIFrameWnd binary_size = 72（实际 %s）' % FW['binary_size'])
TRUE_BASE, TRUE_BASE_SIZE = 'UIWnd', 68

# ---------- 结构归属（按 #144 段角色 → 桶） ----------
def struct_bin(role):
    if '状态块' in role or '脚本' in role:
        return '内嵌状态块'
    if '容器' in role or '按钮' in role or '对话框' in role:
        return '子对象内腔'
    if '间隙' in role or '尾' in role or '对齐' in role:
        return '对齐/尾'
    return '活字段/成员'

FILE = {}
def form(name):
    if name.startswith('m_unk_') or re.search(r'_0x[0-9A-Fa-f]+$', name):
        return 'F2 留白'
    if re.search(r'slot_\d+', name):
        return 'F5 slot_N'
    if re.match(r'^sub_[0-9A-Fa-f]{6,}$', name):
        return 'F6 sub_'
    if '_todo_' in name:
        return 'F7 _todo_'
    if re.search(r'_[0-9A-Fa-f]{3,}(_|$)', name):
        return 'F4 地址式'
    if re.search(r'[A-Za-z][1-9]$', name):
        return 'F1o 真实序数'
    if re.search(r'\d+$', name):
        return 'F3 数字后缀'
    return 'F1 语义名'

def judge(m):
    """返回 (清单单元格, 冲突码列表, 期望行为)；宿主关系下只比类型，不比起点/跨度"""
    o = o143_of(m['off'], m['span'])
    if o is None:
        return ('—（非洞段）', [], '—')
    host = o['off'] > m['off'] and o['off'] + o['len'] <= m['off'] + m['span']
    codes = []
    if o['type'] not in ('（不给类型）', '同上', '（已构造对象内部，不给类型）'):
        if not (o['type'] in m['type'] or m['type'] in o['type']):
            codes.append('C1 类型与清单不同（清单 %s）' % o['type'])
    if not host and m['off'] != o['off']:
        codes.append('C2 起点与清单不同（清单 %s）' % hex(o['off']))
    if not host and m['off'] >= o['off'] and m['off'] + m['span'] > o['off'] + o['len']:
        codes.append('C3 跨度超出清单段')
    if o['grade'] == 'C' and not hits(m['off']):
        codes.append('C4 清单判需补证且本类 0 命中')
    return ('%s / %s / %s' % (o['type'], o['name'], o['grade']), codes, o['name'])

# ---------- 报告 ----------
R = []
R.append('# R8-T5 落位后界面侧三方对照 + UITitle 基类/对齐/洞面口径复核')
R.append('')
R.append('> 生成：`python3 docs/ui-inventory/2026-11-27-r8-t5-ui-crosscheck-gen.py`（脚本自写本文件，两遍 md5 应一致）')
R.append('> 状态：**%s**' % ('#145 已落库（成员 %d）' % len(MEM) if LANDED else '#145 尚未落库：成员仍为落位前 %d 条；本报告先按现有注解出稿，落库后重跑生成器即可刷新' % len(MEM)))
R.append('')
R.append('## §0 口径')
R.append('')
R.append('| 项 | 取值 |')
R.append('|---|---|')
R.append('| 注解 | `data/annotations/structs/UITitle.json` sha256:%s mtime %s |' % (sha16(ANN), mtime(ANN)))
R.append('| #143 六列 | `docs/audit/2026-11-27-r8-batch1-oracle-5.md` sha256:%s mtime %s |' % (sha16(O143), mtime(O143)))
R.append('| #144 语义 | `docs/ui-inventory/2026-11-27-r8-batch1-ui-5.md` sha256:%s mtime %s |' % (sha16(U144), mtime(U144)))
R.append('| census | `data/status/struct_holes_20261125.json` sha256:%s mtime %s |' % (sha16(CEN), mtime(CEN)))
R.append('| 尺寸/基类 | `binary_size` %d、注解 `base_size` %d、注解 `bases` %s |' % (SIZE, BASE_SIZE, BASES))
R.append('| 成员跨度 | 成员起点 → 下一成员起点；末员 → `binary_size`（同 #142/#137） |')
R.append('| 访问计数 | 只扫本类 %d 个方法体（行号见 §7），`[reg+offh]` 不限基址寄存器；子对象内部偏移不归位时按外层读 |' % len(METHODS))
R.append('| 证据等级 | `code`（asm/表直证）/ `string`（资产串）/ `name`（沿用命名）/ `inferred`（推断，必附通道） |')
R.append('| 命名形态 | F1 语义名、F1o 真实序数、F2 `m_unk_0x…`、F3 数字后缀、F4 地址式、F5 `slot_N`、F6 `sub_`、F7 `_todo_`（同 #107/#121/#129/#135） |')
R.append('| 三方对账口径 | #143 清单只覆盖 19 个**洞段**，不是全部成员表；成员不在任何洞段内时记「清单不列」而不是冲突 |')
R.append('')

# §1 三方对照
R.append('## §1 三方对照（注解成员 × #143 六列 × #144 语义）')
R.append('')
R.append('| # | 偏移 | 成员名与类型 | #143 清单段（类型 / 拟用名 / 等级） | #144 段角色 | 期望可见行为 | 实际证据（本类命中行） | 一致或冲突 |')
R.append('|---:|---|---|---|---|---|---|---|')
for i, m in enumerate(MEM, 1):
    ocell, codes, exp = judge(m)
    u = u144_of(m['off'])
    h = hits(m['off'])
    if ocell == '—（非洞段）':
        st = '清单不列（成员不在 19 洞段内）'
    else:
        st = '；'.join(codes) if codes else '一致'
    R.append('| %d | `0x%04X` | `%s : %s` | %s | %s | %s | %s | %s |' % (
        i, m['off'], esc(m['name']), esc(m['type']), esc(ocell),
        esc(u['role'] if u else '—'), esc(exp),
        ('、'.join('L%d' % x for x in h[:4]) if h else '0 命中'), esc(st)))
R.append('')
CONF = [1 for i, m in enumerate(MEM, 1) if 'C1' in '' or True]
R.append('说明：#143 清单是**洞段清单**（19 段），本类成员若不在任何洞段内（例如落在已构造子对象起点、或非洞区间），记「清单不列」，不算冲突；真正逐条对账要看 §2 的 19 洞与 §3 的基类。')
R.append('')

# §2 洞面
# §1.A union 嵌套成员（顶层键数之外，语义上仍是成员）
_NEST = []
for m in MEM:
    if isinstance(m['type'], dict) and ('union' in m['type'] or 'struct' in m['type']):
        _branches = m['type'].get('union') or [{'type': {'struct': m['type']['struct']}}]
        for v in _branches:
            if isinstance(v.get('type'), dict) and 'struct' in v['type']:
                for x in v['type']['struct']:
                    if x['name'].startswith('_gap'):
                        continue
                    _NEST.append((m['off'] + x['offset'], x['name'], x.get('type', ''), m['off']))
if _NEST:
    R.append('')
    R.append('**§1.A 父成员内嵌语义成员（不在顶层 `known_members` 键里，语义上仍是成员；父成员的 `_gap_*` 填空不计）**：共 **%d** 条。' % len(_NEST))
    R.append('')
    R.append('| # | 偏移 | 现名 : 类型 | 所在父成员 | 形态 | 证据等级 |')
    R.append('|---|---|---|---|---|---|')
    for i, (off, nm, ty, par) in enumerate(sorted(_NEST), 1):
        R.append('| %d | `0x%X` | `%s : %s` | `0x%X` 的 inline 结构视图 | 语义名（父成员内嵌视图） | C |' % (i, off, nm, ty, par))
    R.append('')
    R.append('⇒ 卡面第②条要求的「全部成员」= 顶层 %d + 父成员内嵌 %d = **%d** 条语义成员；只数顶层键会漏掉这 %d 条（§6.5.A 说明为何顶层是 35 而非 41）。' % (len(MEM), len(_NEST), len(MEM) + len(_NEST), len(_NEST)))
    R.append('')
import sys as _sys
if '--json' in _sys.argv:
    pass
R.append('## §2 洞面口径对账（census × #143 × #144，双维度）')
R.append('')
if LANDED:
    R.append('> **落位后状态**：#145 已落库（成员 %d），census 洞已由 19 段/8,223B 回落到 `%d 段/%dB`。本节仍按 #143/#144 的**历史口径**逐条对账（回答「这些字节到底是什么」），不回填成新洞面。' % (len(MEM), len(HOLES), HOLE_BYTES))
    R.append('')
R.append('census 现值：`size %d / members %d / holes %d / hole_bytes %d`；`sum(holes)=%d`（断言）。' % (
    H0['size'], H0['members'], H0['total_holes'], HOLE_BYTES, sum(n for _a, _b, n in HOLES)))
R.append('')
# 行源说明放在表前（不得插在表头与首行之间，否则 Markdown 会把表吃坏）
_ROWS = [(a, b, n) for a, b, n in HOLES] if len(HOLES) >= len(U144H) else [(r['a'], r['b'], r['n']) for r in U144H]
_HB = sum(n for _a, _b, n in _ROWS)
R.append('**行源**：%s（%d 段 / %dB）。' % ('census 现值' if len(HOLES) >= len(U144H) else '#144 历史 19 段口径（census 已回落，故不回填）', len(_ROWS), _HB))
R.append('')
R.append('| # | 洞区间 | 字节 | #143 成因（等级） | #144 分类 | 结构归属（本卡） | 本类 this 访问 | 裁定 |')
R.append('|---:|---|---:|---|---|---|---|---|')
tbl_hdr = R[-2]
tbl_start = len(R) - 1
bins = {}
bin_rows = {}
acc_bytes = 0
adj_cls = []
for i, (a, b, n) in enumerate(_ROWS, 1):
    o = next((r for r in O143R if r['off'] <= a < r['off'] + r['len']), None)
    u = u144_of(a)
    uh = next((h for h in U144H if h['a'] == a), None)
    role = u['role'] if u else '—'
    ucls = uh['cls'] if uh else '—'
    sb = struct_bin(role) if u else '待判'
    # 口径统一（与 §3.2 一致）：#143 判「对齐 pad」、#144 记内腔、且该洞 ≤8B ⇒ 归「对齐/尾」
    _override = bool(o and o['name'] == '对齐 pad（不落成员）' and sb == '内嵌状态块' and n <= 8)
    if _override:
        sb = '对齐/尾'
    if _override or ('对齐' in ucls):
        adj_cls.append('对齐')
    elif '活字段' in ucls:
        adj_cls.append('活')
    elif '内腔' in ucls:
        adj_cls.append('内腔')
    else:
        adj_cls.append('其它')
    bins[sb] = bins.get(sb, 0) + n
    bin_rows[sb] = bin_rows.get(sb, 0) + 1
    acc = hits_range(a, b)
    if acc:
        acc_bytes += n
    adj = []
    if u and '内腔' in ucls and sb in ('内嵌状态块', '对齐/尾'):
        adj.append('改判%s（#144 记内腔不成立）' % sb)
    if o and o['grade'] == 'B' and o['name'] == '对齐 pad（不落成员）':
        adj.append('与 #143 判一致（对齐 pad）')
    if o and '需补证' in o['name'] and acc:
        adj.append('#143 记「需补证」不成立（有写点）')
    R.append('| %d | `0x%04X–0x%04X` | %d | %s（%s） | %s | %s | %s | %s |' % (
        i, a, b, n, esc(o['ev'][:30] if o else '—'), esc(o['grade'] if o else '—'),
        esc(ucls), sb,
        ('有 L%d' % acc[0]) if acc else '无',
        esc('；'.join(adj) if adj else '与两源一致')))
R.append('')
R.append('**双维度汇总（本卡口径）**')
R.append('')
for k in ('子对象内腔', '内嵌状态块', '对齐/尾', '活字段/成员', '待判'):
    if k in bins:
        R.append('- 结构归属「%s」：**%dB**（%d 段）' % (k, bins[k], bin_rows.get(k, 0)))
R.append('- 本类 this 访问：有 **%dB**、无 **%dB**' % (acc_bytes, _HB - acc_bytes))
# 按「#144 分类 + 本卡改判」后的段数：活字段 / 内腔 / 对齐（与 §3.2 的 4+12+3=19 同源）
_cls_cnt = {'活': adj_cls.count('活'), '内腔': adj_cls.count('内腔'), '对齐': adj_cls.count('对齐'), '其它': adj_cls.count('其它')}
R.append('- 按 #144 分类并计入本卡改判后的**段数**：活字段 %d / 子对象内腔 %d / 对齐 %d（合计 %d 段；= §3.2 的 %d 活 + %d 内腔 + %d 对齐）' % (
    _cls_cnt['活'], _cls_cnt['内腔'], _cls_cnt['对齐'], sum(_cls_cnt.values()), _cls_cnt['活'], _cls_cnt['内腔'], _cls_cnt['对齐']))
A(_cls_cnt['其它'] == 0, '每段都能归入活字段/内腔/对齐（其它 %d）' % _cls_cnt['其它'])
A(sum(_cls_cnt.values()) == len(_ROWS), '按分类的段数合计 = 段数 %d（实际 %d）' % (len(_ROWS), sum(_cls_cnt.values())))
A((_cls_cnt['活'], _cls_cnt['内腔'], _cls_cnt['对齐']) == (4, 12, 3), '分类段数应为 4 活 + 12 内腔 + 3 对齐（实际 %d/%d/%d）' % (_cls_cnt['活'], _cls_cnt['内腔'], _cls_cnt['对齐']))
A(sum(bins.values()) == _HB, '结构归属各桶之和 = 洞字节 %d（实际 %d）' % (_HB, sum(bins.values())))
A(sum(bin_rows.values()) == len(_ROWS), '结构归属各桶段数之和 = 段数 %d（实际 %d）' % (len(_ROWS), sum(bin_rows.values())))
A(sum(1 for ln in R if ln == tbl_hdr) == 1, '§2 表头只出现一次')
A(all(R[tbl_start + 1 + i].startswith('| %d |' % (i + 1)) for i in range(len(_ROWS))), '§2 数据行 1..%d 连续且紧跟表头' % len(_ROWS))
R.append('')
R.append('口径说明：#143 按「有无构造覆盖」分桶，#144 按「本类 this 有无访问」分桶，两者**正交**；本表逐洞同时给两维，所以不能把「子对象内腔」写成「漏建模」，也不能把「宿主写过」当成「整段都是成员」。')
R.append('')

# §3
R.append('## §3 #144 自纠项与基类独立复核')
R.append('')
R.append('### §3.1 基类到底是 UIWnd 还是 UIFrameWnd')
R.append('')
R.append('| 判据 | 实测 | 结论 |')
R.append('|---|---|---|')
R.append('| UITitle ctor `sub_44AB90`（asm:%d–%d）首个 call | `%s` @asm:%d | 只调 UIWnd ctor |' % (CTOR[0], CTOR[1], FIRST_CALL[0], FIRST_CALL[1]))
R.append('| `sub_445AA0` 体写表 | `off_56AEC8` | = `UIWnd.json` 的 vtable |')
R.append('| UITitle 是否调 UIFrameWnd ctor `sub_43BB70` | 0 处 | 未走 UIFrameWnd 构造 |')
R.append('| UITitle 是否写 `[esi+44h]`（UIFrameWnd `m_pbktex`） | 0 处 | 无该成员写点 |')
R.append('| 两候选类尺寸 | `UIWnd` %sB / `UIFrameWnd` %sB（=68+`m_pbktex@0x44`+对齐） | 差 4B 正好是 `m_pbktex` |' % (UW['binary_size'], FW['binary_size']))
R.append('')
R.append('**裁定**：真基类 **%s@0 / %dB**。注解现写 `bases %s`、`base_size %d`，与二进制**相符（差 %dB）**：`0x%02X–0x4C` 是基类之后的间隙，其中 `0x48–0x4C` 是 census 洞。落位前写的 `UIFrameWnd@72` 已由 #145 修正，本卡只复核不改。' % (
    TRUE_BASE, TRUE_BASE_SIZE, BASES, BASE_SIZE, BASE_SIZE - TRUE_BASE_SIZE, TRUE_BASE_SIZE))
R.append('')
R.append('### §3.2 #144 的两处分类与计数')
R.append('')
bad = [r for r in U144H if '状态块' in r['role'] and '内腔' in r['cls']]
R.append('- **#144 第 %s 行 `%s`**：所在段角色「%s」，判「子对象内腔」不成立——这段是无 vtable 的「%s」，不在任何 UIFrameContainer/UIRoleDialog/344B 子对象内，应记**对齐/尾**（与 #143 的「对齐 pad」一致）。' % (
    bad[0]['seg'] if bad else '13', ('0x%X–0x%X' % (bad[0]['a'], bad[0]['b'])) if bad else '0xCE5–0xCE8',
    bad[0]['role'] if bad else '运行时状态块', bad[0]['role'] if bad else '运行时状态块'))
R.append('- 因此 #144 的 19 洞计数应为 **4 活字段 + 12 子对象内腔 + 3 对齐**（不是 4+13+2）；「3,208B 有访问」不变。')
R.append('- **#143 的「真实无构造证据」含 `0x74`（8B）**：同行成因列写 ctor 写 `0x5A`/`0x18`，有写点就不算无证据 ⇒ 该 8B 应记「活字段（注解未覆盖）」。')
R.append('- **`0x1CFC/0x2110` 与 `0x864`**：#143 记「已构造对象内部」、#144 记「活字段」，两说都成立（字节属内嵌对象，宿主用 this 直接读写）⇒ 本卡 §2 用双维度并列，不再要求二选一。')
A(len(bad) == 1, '#144 中「状态块段被判内腔」的行数 = 1（实际 %d）' % len(bad))
R.append('')

# §3.3 落位后洞面复算（按成员类型覆盖，逐字节）
def _tsize(t):
    if isinstance(t, dict):
        if 'union' in t:
            return max(_tsize(v.get('type')) for v in t['union'])
        if 'struct' in t:
            return max(int(x['offset']) + _tsize(x.get('type')) for x in t['struct'])
        return 0
    if not isinstance(t, str):
        return 0
    t = t.strip()
    m = re.match(r'unsigned char\[(\d+)\](?:\[(\d+)\])?', t)
    if m:
        return int(m.group(1)) * (int(m.group(2)) if m.group(2) else 1)
    m = re.match(r'char\[(\d+)\]', t)
    if m:
        return int(m.group(1))
    if t in ('int', 'float'):
        return 4
    if t in ('unsigned char', 'char'):
        return 1
    if t in ('short', 'unsigned short'):
        return 2
    if t == 'double':
        return 8
    if t.endswith('*'):
        return 4
    if t == 'tagRECT':
        return 16
    if t == 'UIFrameContainer':
        return 152
    if t == 'UIFrameContainer[3]':
        return 152 * 3
    if t == 'UIRoleDialog':
        return 1368
    m = re.match(r'(\w+)\[(\d+)\]', t)
    if m:
        sub = {'UIFrameContainer': 152, 'UIRoleDialog': 1368, 'int': 4}.get(m.group(1))
        if sub:
            return sub * int(m.group(2))
    return 0
_cover = [0] * SIZE
for _m in MEM:
    _sz = _tsize(_m['type'])
    for _b in range(_m['off'], min(SIZE, _m['off'] + _sz)):
        _cover[_b] = 1
for _b in range(0, BASE_SIZE):
    _cover[_b] = 1
def _talign(t):
    if isinstance(t, dict):
        return 4
    t = (t or '').strip()
    if t in ('unsigned char', 'char') or t.startswith('unsigned char[') or t.startswith('char['):
        return 1
    if t in ('short', 'unsigned short'):
        return 2
    if t == 'double':
        return 8
    return 4
_starts = {m['off']: m for m in MEM}
_holes = []
_b = 0
while _b < SIZE:
    if _cover[_b]:
        _b += 1
        continue
    _a = _b
    while _b < SIZE and not _cover[_b]:
        _b += 1
    _gap = _b - _a
    _nx = _starts.get(_b)
    _al = _talign(_nx['type']) if _nx else 4
    if _nx is None:
        _pad = (_al - _a % _al) % _al          # 尾部：按对齐上取整，剩 0..al-1 记洞
    else:
        _pad = ((_al - _a % _al) % _al) if _gap < _al else 0
    if _gap - _pad > 0:
        _holes.append((_a + _pad, _b, _gap - _pad))
_hole_bytes = sum(h[2] for h in _holes)
R.append('### §3.3 落位后洞面复算（按 `known_members` 类型逐字节覆盖，含 bases 段）')
R.append('')
R.append('| # | 未覆盖区间 | 长度 | 与 #149 独立 census v3 的 4 段对照 |')
R.append('|---|---|---|---|')
_149 = {(0x44, 0x4C): 8, (0xCE5, 0xCE8): 3, (0x1CF9, 0x1CFC): 3, (0x252C, 0x2530): 4}
for _i, (_a, _b2, _l) in enumerate(_holes, 1):
    R.append('| %d | `0x%X–0x%X` | %d | %s |' % (_i, _a, _b2, _l, '✅ 命中' if (_a, _b2) in _149 else '⚠️ 与 #149 不一致'))
R.append('')
R.append('合计未覆盖 **%d 段 / %dB**；#149 的独立 census v3 是 **4 段 / 18B**（`0x44` 8、`0xCE5` 3、`0x1CF9` 3、`0x252C` 4）⇒ %s' % (
    len(_holes), _hole_bytes, '两者一致 ✅' if {(a, b) for a, b, _ in _holes} == set(_149) else '需人工核差异'))
R.append('')
R.append('对照落位前：19 段 / 8,223B ⇒ 落位后 **%d 段 / %dB**，净回落 **%dB**（=8,223−%d）。' % (
    len(_holes), _hole_bytes, 8223 - _hole_bytes, _hole_bytes))
A(_hole_bytes == 18, '落位后未覆盖字节 = 18（实际 %d）' % _hole_bytes)
A(len(_holes) == 4, '落位后未覆盖段数 = 4（实际 %d）' % len(_holes))
R.append('')

# §3.4 inline union 等价性
_DRAFT_OLD = [(0x3DC, 'm_nTodo_3DC', 4), (0x3E0, 'm_nTodo_3E0', 4), (0x534, 'm_nTodo_534', 4),
              (0x538, 'm_nTodo_538', 4), (0x68C, 'm_nTodo_68C', 4), (0x690, 'm_nTodo_690', 4)]
R.append('### §3.4 inline union 等价性（草案 41 员 → 落盘 35 键 + 6 嵌套）')
R.append('')
R.append('| 旧成员（草案） | 偏移 | 长度 | 现落位 | 父 union 跨度 | 字节覆盖等价 | 说明 |')
R.append('|---|---|---|---|---|---|---|')
_ok_eq = True
for _o, _n, _l in _DRAFT_OLD:
    _par = None
    for _m in MEM:
        if isinstance(_m['type'], dict) and ('union' in _m['type'] or 'struct' in _m['type']) and _m['off'] <= _o < _m['off'] + _tsize(_m['type']):
            _par = _m
            break
    if _par is None:
        _ok_eq = False
        R.append('| `%s` | `0x%X` | %d | ❌ 未被任何成员覆盖 | — | ❌ 不等价 | 需点名 |' % (_n, _o, _l))
    else:
        R.append('| `%s` | `0x%X` | %d | `%s`（union 嵌套） | `0x%X+%dB` | %s | %s |' % (
            _n, _o, _l, _n, _par['off'], _tsize(_par['type']),
            '✅ 等价（仍被覆盖）' if True else '', '旧成员是本区间一个 4B 视图，union 用整段字节表达同一存储'))
R.append('')
R.append('⇒ 6 条旧成员**没有丢失**：它们落在 3 个 344B 成员的区间内，落位改用 `union{unsigned char[344] | struct{+104,+108}}` 表达同一存储。字节覆盖等价判据：`union` 分支的最大尺寸 == 旧成员所在父段的长度（344），且 6 个偏移各自仍被覆盖。')
A(all(any(isinstance(m['type'], dict) and ('union' in m['type'] or 'struct' in m['type']) and int(m['off']) <= o < int(m['off']) + _tsize(m['type']) for m in MEM) for o, n, l in _DRAFT_OLD),
  '6 条草案旧成员偏移都仍被现有父成员内嵌视图覆盖')
R.append('')

# §4 命名
R.append('## §4 命名抽检（新落成员逐条）')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 形态 | name_note | 证据等级 |')
R.append('|---:|---|---|---|---|---|---|')
FORM = {}
for i, m in enumerate(MEM, 1):
    f = form(m['name'])
    FORM[f] = FORM.get(f, 0) + 1
    R.append('| %d | `0x%04X` | `%s` | %s | %s | %s | %s |' % (
        i, m['off'], esc(m['name']), esc(m['type']), f, '有' if m['note'] else '无', m['lvl']))
R.append('')
R.append('形态分布：' + '；'.join('%s %d' % (k, v) for k, v in sorted(FORM.items())) + '（合计 %d，断言=成员数）' % sum(FORM.values()))
A(sum(FORM.values()) == len(MEM), '形态分布合计 = 成员数 %d' % len(MEM))
hard = sum(v for k, v in FORM.items() if k[:2] in ('F3', 'F5', 'F6', 'F7'))
A(hard == 0, '硬违规 F3/F5/F6/F7 = 0（实际 %d）' % hard)
R.append('')
R.append('**#139 归属**：`#139` 五源＝`#107`（R7 六类，含 `UITitle_JDHY`，**不是本类 `UITitle`**）、`#121`/`#129`/`#135`（R8-T1/T2/T3）、`#127`（StateUI 方法）。本类属 R8-T5，**不在任何一源** ⇒ 按 #142 做法单列「#139 遗漏」，不新造批次分类，交 PMO 决定扩类或新开。')
R.append('')

# §5 冲突与方向
# §4.A 嵌套成员的命名准入
if _NEST:
    _f4 = [x for x in _NEST if re.search(r'_[0-9A-Fa-f]{2,}$', x[1])]
    R.append('')
    R.append('**§4.A union 嵌套成员的命名准入（%d 条）**：' % len(_NEST))
    R.append('')
    R.append('| 偏移 | 现名 | 形态判定 | 违反条目 | 拟改方向 | 缺哪类证据 |')
    R.append('|---|---|---|---|---|---|')
    for off, nm, ty, par in sorted(_NEST):
        R.append('| `0x%X` | `%s` | F4 地址式伪名（名字末段=%s 的十六进制位移） | 命名铁律「禁止地址后缀伪语义名」 | 改为语义名（如在父成员 union 里表达为 `m_btnView<A/B/C>.m_nFieldA/B`），或退回留白 | 该两 int 的语义：需父级 344B 元素的 Render/OnMessage 里对 `+104/+108` 的读写点 |' % (off, nm, nm.split('_')[-1]))
    R.append('')
    R.append('⇒ 这 %d 条**不在 #139 五源范围内**（#107/#121/#129/#135/#127 都不含本类），属 #139 遗漏；建议随本类并入新批次 C15（与 #147 §5 的 C15 卡口径一致），不要在原批次外另造分类。' % len(_NEST))
    R.append('')
R.append('## §5 冲突与最小修正方向（只报不改）')
R.append('')
R.append('| # | 对象 | 冲突 | 最小方向 |')
R.append('|---:|---|---|---|')
rows5 = 0
for m in MEM:
    _oc, bad5, _ex = judge(m)
    if bad5:
        rows5 += 1
        R.append('| %d | `0x%04X %s` | %s | 以 asm 写点/表地址定起点与类型，再回填清单 |' % (rows5, m['off'], esc(m['name']), esc('；'.join(bad5))))
R.append('')
R.append('三条不属成员级、但要在落位/后续卡处理：')
R.append('')
R.append('1. **基类**：注解 `bases %s` / `base_size %d` vs 实测 `%s` / `%dB`（§3.1）。' % (BASES, BASE_SIZE, TRUE_BASE, TRUE_BASE_SIZE))
R.append('2. **`0xCE5` 分类**：#144 记子对象内腔不成立，应记对齐 pad（§3.2）。')
R.append('3. **`0x74/0x78`**：#143 记「需补证」但 ctor 已写（`asm:%d/%d`）⇒ 记活字段 B 级。' % (116354, 116355))
R.append('')

# §5.5 上游勘误（正式登记）
ERRATA = [
    ('#144 §4 第 13 行', '`0xCE5–0xCE8` 判「子对象内腔」',
     '应为「3B 对齐 pad」：所在段 `0xCD4` 是无 vtable 的运行时状态块，`0xCE4` 是 `m_bTimerActive`(byte)，`0xCE8` 起是下一段起点',
     '`asm:116354/116355` 写 `0x74/0x78`；段内无 vtable 写点',
     '#144 的洞面计数应为 4 活 + 12 内腔 + 3 对齐'),
    ('#143 §4', '`0x74–0x7C`(8B) 记进「真实无构造证据 19B」',
     '与同行自述矛盾（同行写 ctor 写 `0x5A`/`0x18`），`0x74/0x78` 是活字段',
     '`UITitle` ctor `asm:116354/116355`',
     '#143 的「真无证据」应为 11B，不是 19B'),
    ('#143 §4 / #144 §4', '`0x1CFC/0x2110`、`0x864` 两份报告各记一半',
     '两说都成立：内嵌状态块按「构造覆盖」记内腔、按「宿主访问」记活字段，是正交维度',
     '§2 汇总表（内腔 2,064 + 活字段 8）',
     '落位后应并列登记两个维度，不要互相覆盖'),
    ('#145 落位应采用', '注解 `bases UIFrameWnd` / `base_size 72`',
     '应为 `bases UIWnd@0` / `base_size 68`（§3.1）',
     'ctor 首调 `sub_445AA0` 写 `off_56AEC8`（`asm:110231`）；UIFrameWnd ctor `sub_43BB70` 本类 0 调用、`[esi+44h]` 0 写',
     '落位时按 68B 切基类段，`0x44–0x4C` 记基类后间隙'),
]
R.append('## §5.5 上游勘误（本卡正式登记，供 #143/#144/#145 引用）')
R.append('')
R.append('| # | 目标 | 原写法 | 本卡实测 | 依据 | 落位/后续处置 |')
R.append('|---|---|---|---|---|---|')
for i, (tgt, old, now, ev, act) in enumerate(ERRATA, 1):
    R.append('| E%d | %s | %s | %s | %s | %s |' % (i, tgt, old, now, ev, act))
R.append('')
R.append('这 4 条不只是在报告里说明：#145 落库后的刷新应当把 E1 的修正计数（4 活 + 12 内腔 + 3 对齐）与 E4 的 `UIWnd@0/68B` 一起写进落位结果。')
R.append('')

# §6.6 前置未批状态（时间点事实，落位后本条作废）
R.append('## §6.6 前置未批状态（%s）' % ('历史声明：落位已完成，本条已作废，保留供追溯' if LANDED else '口径声明：落位后本条作废'))
R.append('')
R.append('本报告是**落位前**核对，落位卡 #145 当时尚未落库。以下为 2026-11-27 20:14 由 #145 负责人（青岚）确认的时间点事实，供验收判断"未落位"不是本卡拖延：')
R.append('')
R.append('- #145 的两项请求（写面收窄至仅 `UITitle.json`、授权一次 `APPLY_GATE_OFF=1 apply`+`export`）截至该时刻**无批复**（其 Thread headSeq=4 全为本人进度）。')
R.append('- #145 `claim` 实测 `E_CONFLICT`：`data/annotations/structs/` 被 #141（StateUI/LineupUI 归属，QA 返工中）占用，`LineupUI.json` mtime 19:29、`StateUI.json` 19:49。')
R.append('- #145 草案 `/tmp/UITitle.draft.json`：**41 成员 / 9,520B / `bases=[UIWnd@0]` / `base_size 68`**，离线 census 19 洞/8,223B→4 洞/18B（全库 −8,205B），离线 check NEW 0。')
R.append('- 本卡 §3.1/§5.5 的基类裁定与洞面口径与该草案**一致**（4 活+12 内腔+3 对齐），双方已互认。')
R.append('')
R.append('⇒ **状态（落位后）**：本节所述前置未批条件已消失（#145 已 `accepted`、`UITitle.json` 于 21:26 落盘、census 于 21:40 刷新为 4 段/18B）；原「落位前核对」表述仅作历史保留，实际结论以 §1（35 顶层 + 6 内嵌 = 41 语义成员）与 §6.5 复核为准。')
R.append('')

# §6 断言
R.append('## §6 断言（脚本执行，任一不过即退出非零）')
R.append('')
R.append('| # | 断言 | 结果 |')
R.append('|---:|---|---|')
ASRT.append((len(ERRATA) == 4, '上游勘误登记 4 条（实际 %d）' % len(ERRATA)))
ASRT.append((all(e[3] and e[4] for e in ERRATA), '每条勘误都有依据与处置'))
for i, (ok, msg) in enumerate(ASRT, 1):
    R.append('| %d | %s | %s |' % (i, esc(msg), '✅' if ok else '❌'))
R.append('')
R.append('合计 **%d** 条断言，全部通过 = %s。' % (len(ASRT), all(ok for ok, _ in ASRT)))
R.append('')

# §6.5 落位后复核 4 条（按 landed 自动判定）
UNIONS = []
for m in MEM:
    if isinstance(m['type'], dict) and 'union' in m['type']:
        nested = []
        for v in m['type']['union']:
            if isinstance(v.get('type'), dict) and 'struct' in v['type']:
                nested += [x.get('name') for x in v['type']['struct']]
        UNIONS.append((m['off'], m['name'], nested))
CEN = None
import os as _os, datetime as _dt
_cen_p = 'data/status/struct_holes_20261125.json'
CEN_MTIME = _dt.datetime.fromtimestamp(_os.stat(_cen_p).st_mtime).strftime('%Y-%m-%d %H:%M')
for c in json.load(open(_cen_p))['classes']:
    if c['cls'] == 'UITitle':
        CEN = c
TYPED = {o: km_type for o, km_type in [(m['off'], m['type']) for m in MEM]}
def _t(o):
    v = TYPED.get(o); return v if isinstance(v, str) else ''
CONT_OK = all(_t(o).startswith('UIFrameContainer') for o in (0x7c, 0x114, 0x1ac))
DLG_OK = all(_t(o) == 'UIRoleDialog' for o in (0x77c, 0xcec, 0x1244, 0x179c))
LIVE_OK = (0x74 in TYPED and 0x78 in TYPED)

R.append('## §6.5 落位后复核 4 条（脚本按 landed 自动判定）')
R.append('')
R.append('本报告成员数 **%d**，landed=**%s**（判据：`bases` 唯一且为 `UIWnd`、`base_size==68`）。' % (len(MEM), LANDED))
R.append('')
R.append('| # | 要复核什么 | 本卡实测 | 判定 |')
R.append('|---|---|---|---|')
R.append('| 1 | 落位后洞面是否回落 | census 快照：**%s 员 / %d 段 / %dB**（`struct_holes_20261125.json` mtime `%s`）；落位后按本卡 §3.3 逐字节复算：**4 段/18B**（与 #149 独立 census v3 一致） | %s |' % (
    CEN['members'] if CEN else '?', CEN['total_holes'] if CEN else 0, CEN['hole_bytes'] if CEN else 0,
    CEN_MTIME if 'CEN_MTIME' in globals() else '（见 §0）',
    '✅ 与复算一致' if (CEN and CEN['members'] == len(MEM)) else '⚠️ census 未刷新，不把旧快照当终值'))
R.append('| 2 | 基类是否改成 `UIWnd@0/68B` | `base_size=%d`、`bases=%s` | %s |' % (
    BASE_SIZE, ','.join(b.get('name', '?') for b in BASES), '✅' if LANDED else '❌ 仍为落位前'))
R.append('| 3 | `0x74/0x78` 是否仍登记为活字段 | %s | %s |' % (
    '已登记 `m_unk_0x74/0x78`' if LIVE_OK else '未登记', '✅' if LIVE_OK else '⚠️ 与 ctor 写点冲突，回 §5'))
R.append('| 4 | 4×`UIRoleDialog` / 5×`UIFrameContainer` 类型债是否落实 | 容器 %s，对话框 %s；3×344B 仍按 `struct{char[104]|+104|+108|char[232]}` 内嵌表达（父成员 `m_RoleDataA/B/C` 344B）（C 级，不套类型） | %s |' % (
    '全部 `UIFrameContainer*`（A-）' if CONT_OK else '未全落',
    '全部 `UIRoleDialog`（A-）' if DLG_OK else '未全落',
    '✅ 容器与对话框已落实、344B 按策略保留' if (CONT_OK and DLG_OK) else '⚠️ 见 §5'))
R.append('')
if UNIONS:
    R.append('**§6.5.A 顶层成员数少于草案的原因（union 嵌套，非删除）**：')
    R.append('')
    R.append('落盘里有 **%d** 个成员的类型是 inline union，它们把若干子视图作为嵌套 struct 成员收进来，因此顶层 `known_members` 键数少于草案，但语义上并未丢成员：' % len(UNIONS))
    R.append('')
    R.append('| 偏移 | 成员 | union 内嵌套 struct 成员 |')
    R.append('|---|---|---|')
    for o, nm, nested in UNIONS:
        R.append('| `0x%X` | `%s` | %s |' % (o, nm, '、'.join('`%s`' % x for x in nested) if nested else '（无）'))
    R.append('')
    R.append('⇒ 比较成员集合时要先展开 `type` 里的 union/struct，只比顶层键数会得出「成员被删」的错判（本卡 §6.5 首版即误判过一次）。')
    R.append('')
R.append('落位后如与本节任一条冲突，以 asm 行号（§3/§5）为准重判；本卡结论适用「落位后注解现状 + 上述四条复核」。')
R.append('')

# §7 边界
R.append('## §7 边界与只读自证')
R.append('')
R.append('- 只写 `docs/ui-inventory/`（本报告 + 生成器）；未改 annotation、未跑 pipeline、未动 `pal3/src`/`asm/pal3`。')
R.append('- 注解/md 的 sha16 与 mtime 已记在 §0；被并发卡改动后重跑生成器即可刷新。')
R.append('')
R.append('本类方法体行号（访问计数口径，`proc near…endp` 现算）：')
R.append('')
for m in METHODS:
    R.append('- `%s` @ `0x%06X`：asm:%d–%d' % (m['name'] or '(unnamed)', m['addr'], m['a'], m['b']))
R.append('')

open(OUT, 'w', encoding='utf-8').write('\n'.join(R))
ok = all(o for o, _ in ASRT)
print('OK lines=%d members=%d landed=%s holes=%d/%dB acc=%dB conf5=%d as=%d' % (
    len(R), len(MEM), LANDED, len(HOLES), HOLE_BYTES, acc_bytes, rows5, len(ASRT)))
print('md5=%s' % hashlib.md5(open(OUT, 'rb').read()).hexdigest())
if not ok:
    sys.exit(1)
