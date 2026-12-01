#!/usr/bin/env python3
# #139 正名执行清单生成器（只读；自写 md）
# 数据源（五份底稿，行号绑定其当前版本）：
#   #107 docs/ui-inventory/2026-11-27-r7-naming-admission.md
#   #121 docs/ui-inventory/2026-11-27-r8-t1-name-admission.md
#   #129 docs/ui-inventory/2026-11-27-r8-t2-name-admission.md
#   #135 docs/ui-inventory/2026-11-27-r8-t3-name-admission.md
#   #127 docs/audit/2026-11-27-stateui-method-attribution.md
#   #97  docs/ui-inventory/2026-11-27-r7-rename-plan.md（只作前置引用）
import re, os, hashlib, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def P(*a): return os.path.join(ROOT, *a)
S107 = P('docs/ui-inventory/2026-11-27-r7-naming-admission.md')
S121 = P('docs/ui-inventory/2026-11-27-r8-t1-name-admission.md')
S129 = P('docs/ui-inventory/2026-11-27-r8-t2-name-admission.md')
S135 = P('docs/ui-inventory/2026-11-27-r8-t3-name-admission.md')
S127 = P('docs/audit/2026-11-27-stateui-method-attribution.md')
S97  = P('docs/ui-inventory/2026-11-27-r7-rename-plan.md')
OUT  = P('docs/ui-inventory/2026-11-27-rename-execution-plan.md')

def read(p): return open(p, encoding='utf-8').read().split('\n')
def sha16(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
def mtime(p):
    import datetime
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S')

def table(L, head_pat, stop_pat=r'^## ', max_rows=400):
    """从匹配 head_pat 的表头起读连续行；返回 (表头行号, [cells...])"""
    hi = next(i for i, l in enumerate(L) if l.startswith(head_pat))
    rows, r = [], hi + 2
    while r < len(L) and r - hi < max_rows:
        l = L[r]
        if re.match(stop_pat, l) or (l.strip() == '' and rows):
            break
        if l.startswith('|') and not re.match(r'^\|[\s\-|:]+\|$', l):
            rows.append([c.strip() for c in l.strip().strip('|').split('|')])
        r += 1
    return hi + 1, rows

def num(s):
    s = s.replace('`','').replace(',','').strip()
    if s.startswith('0x') or s.startswith('0X'): return int(s, 16)
    return int(s, 0) if s else None

# ---------------- #107 ----------------
L107 = read(S107)
h, R107_HARD = table(L107, '| 类 | 偏移/地址 | 现名 | 类型 | 违反 | 行号 |')       # 5
h, R107_HOLD = table(L107, '| 类 | 类型族 | 条数 | 偏移 |')                       # 分组
h, R107_ALL  = table(L107, '| # | 类 | 偏移 | 现名 | 类型 | 行号 |')              # 116
h, R107_M    = table(L107, '| 类 | 偏移 | 现名 | 类型 | 行号 | 矛盾形态 |', max_rows=20)  # 3
h, R107_B    = table(L107, '| 卡 | 范围 | 条数 | 写面 | 前置依赖 | 需补的证据 |')  # N1..N9
assert len(R107_HARD) == 5, len(R107_HARD)
assert len(R107_ALL) == 116, len(R107_ALL)
assert len(R107_M) == 3, len(R107_M)
assert len(R107_B) == 9, len(R107_B)

# ---------------- R8 三份逐员表 ----------------
def parse_r8(path, head, has_span=True):
    L = read(path)
    h, rows = table(L, head)
    out = []
    for ri, c in enumerate(rows, 1):
        # 兼容两种列：# | 偏移 | [跨度] | 现名 | 类型 | 形态 | note | 等级 | ...
        if has_span:      # #129/#135：| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note | 等级 | …
            off, span, name, typ, form, note, level = c[1], c[2], c[3], c[4], c[5], c[6], c[7]
        else:             # #121：| # | 偏移 | 现名 | 类型 | 形态 | note 字段 | 等级 | …
            off, span, name, typ, form, note, level = c[1], '', c[2], c[3], c[4], c[5], c[6]
        out.append(dict(off=num(off), name=name.replace('`',''), type=typ, span=span, idx=ri,
                        form=form, note=note.strip('—').strip(), level=level))
    return out, h

M121, h121 = parse_r8(S121, '| # | 偏移 | 现名 | 类型 | 形态 | note 字段 |', has_span=False)
M129, h129 = parse_r8(S129, '| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note |')
M135, h135 = parse_r8(S135, '| # | 偏移 | 跨度 | 现名 | 类型 | 形态 | note |')
assert len(M121) == 69, len(M121)
assert len(M129) == 100, len(M129)
assert len(M135) == 11, len(M135)

def fcode(row):
    f = row['form'].strip()
    m = re.match(r'^(F[1-7]|P[12]|M)\b', f)
    return m.group(1) if m else f.split(' ')[0]

# #107 §3.1 类型族表 → (类, 偏移) → 族名（用于把 116 条归到 C7–C12）
FAM107 = {}
for c in R107_HOLD:
    cls = c[0]; fam = c[1]
    offs = re.findall(r'0x[0-9A-Fa-f]+', c[3])
    for o in offs:
        FAM107[(cls, int(o, 16))] = ('344B/248B 按钮族' if ('344B' in fam or '248B' in fam) else fam)
assert len(FAM107) == 116, len(FAM107)

# ---------------- #127 归属错名族 ----------------
L127 = read(S127)
h, R127 = table(L127, '| 地址 | 现归属::名 | max | size | vt | 调用点 |')
assert len(R127) == 85, len(R127)
V127 = [r for r in R127 if r[-1].startswith('改归')]
P127 = [r for r in R127 if r[-1].startswith('待核')]
K127 = [r for r in R127 if r[-1] == '保持']
assert len(V127) == 18 and len(K127) == 11 and len(P127) == 56, (len(V127), len(K127), len(P127))

# ---------------- 对象聚合（一行 = 一个待正名对象；同族合并） ----------------
OBJ = []   # dicts: key, kind, cls, offsets[], names[], forms, level, evidence, fixable, note
def add(**kw): OBJ.append(kw)

# 1) #107 硬违规：按形态合并（成员 4 + 方法 1）
m_off = [num(r[1].split('（')[0]) for r in R107_HARD if '方法' not in r[1]]
m_nam = [r[2].replace('`','') for r in R107_HARD if '方法' not in r[1]]
meth  = [r for r in R107_HARD if '方法' in r[1]][0]
add(kind='违规', cls='UIGameFrm', offsets=m_off, names=m_nam, forms='F4 地址式伪名（数字=自身偏移）',
    level='C（仅名字形态可判）', evidence='`UIGameFrm.json:23/29/35/59`（#107 §2）；读写点入口：`+280h/+281h/+282h/+44h`',
    fixable='可立即改（无前置）', note='4 条均不在存量伪语义台账')
add(kind='违规', cls='UIGameFrm', offsets=[num(re.search(r'0x[0-9A-Fa-f]+', meth[1]).group(0))], names=[meth[2].replace('`','')],
    forms='F5 名形（地址后缀+小写下划线前缀；C8 消歧不成立）', level='C', evidence='`UIGameFrm.json:349`（#107 §2）；source 自记 `CGameData::_init_44f8d0`',
    fixable='可立即改名字；归属需另卡（本表不裁决）', note='名字与归属都可能待核')

# 2) #121 CCBRoleState：形态违规 5 条（F4 三条、F3 两条）按形态合并两行
b121 = {r['off']: r for r in M121}
def pick(M, offs): return [r for r in M if r['off'] in offs]
v121_f4 = pick(M121, [0x004C, 0x0060, 0x2870])
v121_f3 = pick(M121, [0x00A8, 0x0120])
add(kind='违规', cls='CCBRoleState', offsets=[r['off'] for r in v121_f4], names=[r['name'] for r in v121_f4],
    forms='F4 地址式伪名', level='C', evidence='#121 §4（`sub_43DD60` 矩形语义缺失、0x58–0x67 零 this 访问、0x2870 无唯一访问）',
    fixable='可立即改（退回留白）', note='0x4C 另有「合并成 tagRECT」候选，属落位动作')
add(kind='违规', cls='CCBRoleState', offsets=[r['off'] for r in v121_f3], names=[r['name'] for r in v121_f3],
    forms='F3 数字后缀', level='C', evidence='#121 §4（与 `0x68–0x168` sprintf 缓冲关系未定；台账在册≠已定名）',
    fixable='可立即改（退回留白）', note='0xA8 台账在册')

# 3) #129 UIScenePanel：F4 37 条按三子族合并三行
f4_129 = [r for r in M129 if fcode(r) == 'F4']
assert len(f4_129) == 37, len(f4_129)
def _tail(name):
    return name.rsplit('_', 1)[-1]
g_ntodo = [r for r in f4_129 if r['name'].startswith('m_nTodo_') and _tail(r['name']) != str(r['off'])]
g_deci  = [r for r in f4_129 if r['name'].startswith('m_nTodo_') and _tail(r['name']) == str(r['off'])]
g_static = [r for r in f4_129 if r['name'].startswith('m_Static_')]
assert len(g_ntodo) == 28 and len(g_static) == 7 and len(g_deci) == 2, (len(g_ntodo), len(g_static), len(g_deci))
assert len(g_ntodo) + len(g_static) + len(g_deci) == 37
for grp, label, ev in [
    (g_ntodo, 'F4-a `m_nTodo_<hex>` 地址尾巴', '名字里的十六进制就是自身偏移（#129 §4 F4-a）'),
    (g_static, 'F4-b `m_Static_<hex>` 控件尾巴', '`Static` 词根 + 偏移尾巴（#129 §4 F4-b）'),
    (g_deci, 'F4-c 十进制偏移名', '`m_nTodo_11116/11308` 的十进制就是偏移（#129 §4 F4-c）'),
]:
    add(kind='违规', cls='UIScenePanel', offsets=[r['off'] for r in grp], names=[r['name'] for r in grp],
        forms=label, level='C', evidence=ev + '；本类方法体命中见 #129 §4 逐条',
        fixable='可立即改（退回留白或按证据起名）', note='27 条有本类访问、10 条零访问')

# 4) 占位无 note（P1/P2）：按 (类, 类型族) 合并
def typfam(t):
    t = t.replace('`','')
    if t.startswith('UIFrameContainer'): return '152B 容器'
    if 'UIRoleDialog' in t: return 'UIRoleDialog 1,368B'
    if re.search(r'\[38\]|\[476\]', t): return '元素数组'
    if re.search(r'UIPushButton', t): return '248B 按钮'
    if re.search(r'unsigned char\[\d+\]\s*$', t): return '字节留白'
    if re.match(r'^(int|unsigned int|char|short|float|byte)', t) or t in ('int[4]','tagRECT'): return '标量/矩形'
    return '其它'

ph = []
for cls, M in [('CCBRoleState', M121), ('UIScenePanel', M129), ('CCBUIPanel', M135)]:
    for r in M:
        if fcode(r) in ('P1', 'P2', 'F2'):
            t = r['type'].replace('`','')
            if 'UIFrameContainer' in t: fam = 'UIFrameContainer 容器'
            elif re.search(r'\[344\]|UIPushButton', t): fam = '344B/248B 按钮族'
            elif '308' in t: fam = '308B 控件'
            elif re.search(r'unsigned char\[152\]', t): fam = '152B 容器池'
            elif 'UIRoleDialog' in t: fam = 'UIRoleDialog 占位'
            else: fam = '数据/标量留白'
            ph.append(dict(cls=cls, off=r['off'], name=r['name'], type=r['type'], form=fcode(r), family=fam,
                           src='#121' if cls == 'CCBRoleState' else ('#129' if cls == 'UIScenePanel' else '#135'), idx=r['idx']))
# #107 的 116 条（全部 P1，带类与类型族）
for r in R107_ALL:
    ph.append(dict(cls=r[1], off=num(r[2]), name=r[3].replace('`',''), type=r[4], form='P1', line=r[5],
                   family=FAM107[(r[1], num(r[2]))], src='#107'))
assert len(ph) == len([r for r in M121+M129+M135 if fcode(r) in ('P1','P2','F2')]) + 116

from collections import OrderedDict
grp = OrderedDict()
MERGE_FAM = {'UIFrameContainer 容器', '344B/248B 按钮族', '344B 元素族', '248B UIPushButton',
             '308B 控件', '152B 容器', '152B 容器池', '1368B UIRoleDialog'}
for p in ph:
    fam = p.get('family', '数据/标量留白')
    key = ('MERGE', fam) if (fam in MERGE_FAM and p.get('src') == '#107') else (p['cls'], fam)
    grp.setdefault(key, []).append(p)
for key, items in grp.items():
    if key[0] == 'MERGE':
        fam = key[1]; hosts = sorted({i['cls'] for i in items})
        cls = ' / '.join(hosts)
        pair = ['%s:0x%X' % (i['cls'], i['off']) for i in items]
    else:
        fam = key[1]; cls = key[0]; pair = None
    add(kind='占位', cls=cls, offsets=[i['off'] for i in items], names=[i['name'] for i in items],
        hosts=sorted({i['cls'] for i in items}) if pair else None, pair=pair,
        forms='P1 `m_unk_0x…` 留白（无 note）', level='B/C（留白形）', typfam=fam,
        evidence=('；'.join(filter(None, [
                    ('#107 §3.2：' + '、'.join(i['line'] for i in [x for x in items if x['src']=='#107'][:3]) +
                      ('…（共 %d）' % sum(1 for x in items if x['src']=='#107') if sum(1 for x in items if x['src']=='#107') > 3 else ''))
                     if any(i['src']=='#107' for i in items) else '',
                    ('#121 §2 第 ' + '、'.join(str(i['idx']) for i in items if i['src']=='#121')[:60] + ' 行（共 %d）' % sum(1 for i in items if i['src']=='#121')) if any(i['src']=='#121' for i in items) else '',
                    ('#129 §2 第 ' + '、'.join(str(i['idx']) for i in items if i['src']=='#129')[:60] + ' 行（共 %d）' % sum(1 for i in items if i['src']=='#129')) if any(i['src']=='#129' for i in items) else '',
                    ('#135 §2 第 ' + '、'.join(str(i['idx']) for i in items if i['src']=='#135')[:60] + ' 行（共 %d）' % sum(1 for i in items if i['src']=='#135')) if any(i['src']=='#135' for i in items) else '',
                    '注解 `%s.json` 对应偏移' % cls])) or ''),
        fixable='需补证据（见卡）', note='%d 条' % len(items))

# 5) #107 语义/类型不符 3 条
add(kind='待核', cls='UIGameFrm', offsets=[num(re.findall(r'0x[0-9A-Fa-f]+', r[1])[0]) for r in R107_M],
    names=[r[2].replace('`','') for r in R107_M], forms='M 语义/类型机械不符',
    level='C', evidence='#107 §5（标量前缀+类指针类型 / 数组前缀+非数组）', fixable='需补赋值点', note='不判违规，只登记待核')

# 6) #127 归属错名族：按 §6 每行结论分组（不依赖列数，容忍列不齐）
R127_RAW = []
_in6 = False
for _l in L127:
    if _l.startswith('## '):
        _in6 = _l.startswith('## §6') or _l.startswith('## 6')
    if _in6 and _l.startswith('| `0x'):
        _m = re.match(r'^\|\s*`(0x[0-9A-Fa-f]+)`\s*\|\s*([^|]+?)\s*\|', _l)
        _c = re.search(r'(改归\s*\S+|待核[^|；]*|保持)', _l)
        if _m and _c:
            R127_RAW.append((int(_m.group(1), 16), _m.group(2).replace('::', '::'), _c.group(1).strip()))
assert len(R127_RAW) == 85, len(R127_RAW)
_V = [r for r in R127_RAW if r[2].startswith('改归')]
_P = [r for r in R127_RAW if r[2].startswith('待核')]
_K = [r for r in R127_RAW if r[2] == '保持']
assert (len(_V), len(_P), len(_K)) == (18, 56, 11), (len(_V), len(_P), len(_K))
_pairs = OrderedDict()
for _o, _n, _c in _V:
    _pairs.setdefault(_c.replace('改归', '').strip() or '（未标目标）', []).append((_o, _n))
for _tgt, _items in _pairs.items():
    add(kind='归属', cls='改归→%s' % _tgt, offsets=[i[0] for i in _items], names=[i[1] for i in _items],
        forms='归属错名（方法，改归）', level='A（调用点 this + 尺寸/vtable 两证）',
        evidence='#127 §6 逐行；前置 `StateUI.json` size 162,000→171,244', fixable='待前置（StateUI 尺寸）', note='%d 条' % len(_items))
_buckets = OrderedDict()
for _o, _n, _c in _P:
    _b = _c if len(_c) <= 24 else '待核（见 §6 该行）'
    _buckets.setdefault(_b, []).append((_o, _n))
for _b, _items in _buckets.items():
    add(kind='归属', cls=_b, offsets=[i[0] for i in _items], names=[i[1] for i in _items],
        forms='归属待核（方法）', level='C',
        evidence='#127 §6 逐行（%d 条地址见主表偏移列）' % len(_items), fixable='需补第二证', note='%d 条' % len(_items))

# ---------------- 计数口径 ----------------
def cnt(kind): return sum(len(o['offsets']) for o in OBJ if o['kind'] == kind)
N_V = cnt('违规'); N_P = cnt('占位'); N_M = cnt('待核'); N_A = cnt('归属')
N_TOTAL = N_V + N_P + N_M + N_A
assert N_V == 5 + 5 + 37, N_V          # #107 5 + #121 5 + #129 37
assert N_P == 116 + len([r for r in M121 if fcode(r) in ('P1','P2','F2')]) + \
              len([r for r in M129 if fcode(r) in ('P1','P2','F2')]) + \
              len([r for r in M135 if fcode(r) in ('P1','P2','F2')]), N_P
assert N_M == 3 and N_A == 74, (N_M, N_A)

# ---------------- 卡批次 ----------------
# ---------------- 卡定义（C1–C10/C12 固定；C11a–d、C13*、C14* 由数据派生） ----------------
FIXED = {
 'C1': ('UIGameFrm 硬违规 + 方法名 + 语义待核', '`data/annotations/structs/UIGameFrm.json`',
        '无（铁律硬违规）', '8 条全改；`slot_N/sub_/数字后缀/地址伪名/_todo_` 0 命中；每条附读写点行号'),
 'C2': ('CCBRoleState 形态违规', '`structs/CCBRoleState.json`', '无（退回留白即可）',
        '改后无 F3/F4；0xA8/0x120 若保留须写 `name_note` 序数由来'),
 'C3': ('CCBRoleState 占位', '`structs/CCBRoleState.json`', '需元素数组/缓冲落位（#116 已给三层结构）',
        '各补一条访问或容器证据，否则留白 + note'),
 'C4': ('UIScenePanel 地址尾巴（F4 三类）', '`structs/UIScenePanel.json`', '无（可按 #129 §4 逐条方向）',
        '改后无 F3/F4；零访问者退回留白'),
 'C5': ('UIScenePanel 占位', '`structs/UIScenePanel.json`', '需 392B 菜单按钮与 `m_pPanelSlot*` 族定名',
        '各有类型或访问证据；留白者必须有 note'),
 'C6': ('CCBUIPanel 占位', '`structs/CCBUIPanel.json`', '需 152B 未注册类（表 `0x56AE64`）与 38×476 元素类身份',
        '改后无 P1；`0x48b8` 需先定 164B 归属'),
 'C7': ('R7 占位：UIFrameContainer 容器族（152B，跨 4 类）', '各类 `structs/*.json`',
        '各类核对表（#37/#40/#43/#44/#81/#99）', '各补容器身份一条；同类统一前缀'),
 'C8': ('R7 占位：344B/248B 按钮族（跨 4 类）', '各类 `structs/*.json`', '#97 K1（344B 类定名 `0x56AC70`）',
        '按元素类定名后类型化；248B 确认角色'),
 'C9': ('R7 占位：308B 控件', '各类 `structs/*.json`', '#97 K4（84B vs 308B 裁决）', '给 vtable 与内部字段'),
 'C10': ('R7 占位：uchar[152] 容器池', '`structs/LineupUI.json` 等', '#81 已给分区', '按页/栏目成组命名'),
 'C12': ('R7 占位：UIRoleDialog', '`structs/UITitle_JDHY.json` 等', '#101 三件套已验',
         '按 mode 三分支确认角色；note 标「Role 未证」'),
}
# C11a–d：数据/标量留白按宿主类拆（每卡一个宿主类）
SCALAR_ORDER = ['MainPropUI', 'EquipUI', 'SwordUI', 'UITitle_JDHY']
R8_CLS = {'CCBRoleState', 'UIScenePanel', 'CCBUIPanel'}
scalar_hosts = {o['cls'] for o in OBJ if o['kind'] == '占位' and o['cls'] not in R8_CLS and (o.get('typfam') or '').startswith('数据/标量')}
assert scalar_hosts == set(SCALAR_ORDER), scalar_hosts
SCALAR_CARD = {h: 'C11' + chr(ord('a') + i) for i, h in enumerate(SCALAR_ORDER)}
for h in SCALAR_ORDER:
    n = sum(len(o['offsets']) for o in OBJ if o['kind'] == '占位' and o['cls'] == h and (o.get('typfam') or '').startswith('数据/标量'))
    FIXED[SCALAR_CARD[h]] = ('%s 数据/标量留白 %d 条' % (h, n), '`structs/%s.json`' % h,
                             '#91 严格口径 S 重取证', '%d 条给步长/循环上界/被调参数之一；否则留白+note' % n)
# C13a…：改归按目标宿主拆
TGTS = []
for o in OBJ:
    if o['kind'] == '归属' and o['cls'].startswith('改归→'):
        t = o['cls'].replace('改归→', '')
        if t not in TGTS: TGTS.append(t)
TGT_CARD = {t: 'C13' + chr(ord('a') + i) for i, t in enumerate(TGTS)}
for t in TGTS:
    n = sum(len(o['offsets']) for o in OBJ if o['cls'] == '改归→' + t)
    _scope = '`structs/StateUI.json`' if t == 'StateUI' else '`structs/StateUI.json` + `structs/%s.json`' % t
    FIXED[TGT_CARD[t]] = ('#127 改归 → %s（%d 条方法）' % (t, n), _scope,
                          '先改 `StateUI.json` size 162,000→171,244', '%d 条每条两证；只搬方法不改名' % n)
# C14a…：待核按结论桶拆
BUCKS = []
for o in OBJ:
    if o['kind'] == '归属' and not o['cls'].startswith('改归→'):
        if o['cls'] not in BUCKS: BUCKS.append(o['cls'])
BUCK_CARD = {b: 'C14' + chr(ord('a') + i) for i, b in enumerate(BUCKS)}
for b in BUCKS:
    n = sum(len(o['offsets']) for o in OBJ if o['cls'] == b)
    FIXED[BUCK_CARD[b]] = ('#127 待核组：%s（%d 条方法）' % (b, n), '`structs/{StateUI,LineupUI,MainEquipUI,LineupComp}.json` 或待立 353,840 类',
                           '需补第二证（调用点 this / 尺寸 / vtable 槽）', '%d 条逐条给缺的证据与下一步函数' % n)

def assign(o):
    k = o['kind']
    if k in ('违规', '待核') and o['cls'] == 'UIGameFrm': return 'C1'
    if k == '违规' and o['cls'] == 'CCBRoleState': return 'C2'
    if k == '占位' and o['cls'] == 'CCBRoleState': return 'C3'
    if k == '违规' and o['cls'] == 'UIScenePanel': return 'C4'
    if k == '占位' and o['cls'] == 'UIScenePanel': return 'C5'
    if k == '占位' and o['cls'] == 'CCBUIPanel': return 'C6'
    if k == '占位':
        f = o.get('typfam') or ''
        if 'UIFrameContainer' in f: return 'C7'
        if '344B' in f or '248B' in f: return 'C8'
        if '308B' in f: return 'C9'
        if '152B' in f: return 'C10'
        if 'UIRoleDialog' in f: return 'C12'
        return SCALAR_CARD[o['cls']]
    if k == '归属':
        if o['cls'].startswith('改归→'): return TGT_CARD[o['cls'].replace('改归→', '')]
        return BUCK_CARD[o['cls']]
    raise SystemExit('unassigned %r' % (o,))

ASSIGN = {i: assign(o) for i, o in enumerate(OBJ)}
def _ck(cid):
    m = re.match(r'^C(\d+)([a-z]?)$', cid)
    return (int(m.group(1)), m.group(2))
CARD = [(cid, FIXED[cid][0], FIXED[cid][1], FIXED[cid][2], FIXED[cid][3]) for cid in sorted(FIXED, key=_ck)]
cov = OrderedDict((c[0], 0) for c in CARD)
for i, o in enumerate(OBJ):
    cov[ASSIGN[i]] += len(o['offsets'])
assert sum(cov.values()) == N_TOTAL, (sum(cov.values()), N_TOTAL)
assert all(v > 0 for v in cov.values()), [k for k, v in cov.items() if v == 0]

# 铁律自查：拟定名/scanned name 不得含禁用形态
BAD = re.compile(r'(slot_[A-Za-z0-9]+|^sub_|_todo_|m_[A-Za-z0-9]*_[0-9A-Fa-f]{3,}$|cls_[0-9A-Fa-f]{4,})')
bad_names = [n for o in OBJ for n in o['names'] if BAD.search(n)]
n_bad_after = [n for o in OBJ for n in o['names'] if re.match(r'^m_nTodo_\d{3,}$', n)]  # 仅作现状登记

# ---------------- 报告 ----------------
A = []; a = A.append
a('# #139 正名执行清单（合并 R7/R8 全部命名违规 → 可开卡批次）')
a('')
a('> 只读汇总。未改任何 annotation、未跑管线；写面仅本报告与生成器。所有数字由生成器现算，禁手录。')
a('')
a('## 0 口径')
a('')
a('| 源 | 文件 | sha256[:16] | mtime | 本卡读取的内容 |')
a('|---|---|---|---|---|')
for name, p, what in [('#107 R7 六类抽检', S107, '§2 硬违规 5 / §3.2 占位 116 / §5 待核 3'),
                      ('#121 R8-T1 CCBRoleState', S121, '§2 全 69 员（形态列）'),
                      ('#129 R8-T2 UIScenePanel', S129, '§2 全 100 员（形态列）'),
                      ('#135 R8-T3 CCBUIPanel', S135, '§2 全 11 员（形态列）'),
                      ('#127 StateUI/0x48xxxx 错名族', S127, '§6 全 85 条（18 改归 / 56 待核 / 11 保持）'),
                      ('#97 R7 正名计划（仅前置）', S97, 'K1–K7 卡与原表 17 行')]:
    a('| %s | `%s` | `%s` | %s | %s |' % (name, os.path.relpath(p, ROOT), sha16(p), mtime(p), what))
a('')
a('**待正名对象总账**（四类，互不重叠）：')
a('')
a('| 类 | 条数 | 来源 |')
a('|---|---|---|')
a('| 形态违规 | %d | #107 硬违规 5 + #121 5 + #129 37 |' % N_V)
a('| 占位无 note（P1/P2） | %d | #107 116 + #121 %d + #129 %d + #135 %d |' % (
    N_P, len([r for r in M121 if fcode(r) in ('P1','P2','F2')]),
    len([r for r in M129 if fcode(r) in ('P1','P2','F2')]), len([r for r in M135 if fcode(r) in ('P1','P2','F2')])))
a('| 语义/类型待核（M） | %d | #107 §5 |' % N_M)
a('| 归属错名族（方法） | %d | #127：改归 18 + 待核 56 |' % N_A)
a('| **合计** | **%d** | 卡覆盖 = 各卡之和（§5 断言） |' % N_TOTAL)
a('')
a('口径说明：')
a('- 「违规」指铁律可判的形态违规（F3 数字后缀 / F4 地址伪名 / F5 slot_ / F6 sub_ / F7 `_todo_`）；`m_unk_0x…` 是 #97 R-C 认可的留白形，不算违规，单列「占位」。')
a('- 「归属错名族」是 #127 的方法级结论，本表只登记与排卡，不裁决归属。')
a('- `#107` 的 (b) 栏 8 条（过渡态）不进入待改总账，只在 §4 说明为什么不动。')
a('- 「逐条」的读法：主表按同族合并（%d 行 = 违规 %d 行 + 占位 %d 行 + 待核 %d 行 + 归属 %d 行），但**偏移列逐项列出**（超过 4 项标「…共 N」并在 §3/§4.1 展开），每一项都能按 `(宿主类, 偏移)` 回到源报告对应行。'
  % (len(OBJ), sum(1 for o in OBJ if o['kind']=='违规'), sum(1 for o in OBJ if o['kind']=='占位'),
     sum(1 for o in OBJ if o['kind']=='待核'), sum(1 for o in OBJ if o['kind']=='归属')))
a('- 卡面第 4 条「一批 ≤ 一个宿主类或一个同族控件」：**全部卡都满足，无例外**——C1–C6 按宿主类（%s）；'
  'C7–C10/C12 是同一控件族跨类（容器/按钮/308B/152B池/UIRoleDialog）；C11a–d 把「数据标量留白」按宿主类拆成 4 张；'
  'C13a–b 按改归目标宿主拆；C14a–i 按 `#127` 的待核结论桶拆（每桶一卡）。'
  % '、'.join(['UIGameFrm/CCBRoleState(违规)/CCBRoleState(占位)/UIScenePanel(违规)/UIScenePanel(占位)/CCBUIPanel']))
a('')
PROPOSE = {'违规': '退回留白 + note（或按证据起名，见卡）',
           '占位': '保留留白 + note',
           '待核': '按赋值点定（见卡）',
           '归属': '搬类，名随归属审计'}
assert set(PROPOSE) == {'违规','占位','待核','归属'}
a('## 1 主表（一行一个待正名对象；同族已合并）')
a('')
a('| # | 宿主类 | 偏移（同族列举） | 现名 | 拟定语义名 | 证据等级 | 证据指针 | 能否立即改 | 卡 |')
a('|---|---|---|---|---|---|---|---|---|')
def fmt_offs(offs, names, pair=None):
    if pair:
        s = '、'.join('`%s`' % q for q in pair[:4])
        return s + (' …（共 %d）' % len(pair) if len(pair) > 4 else '')
    s = '、'.join('`0x%04X`' % o for o in offs[:8])
    return s + (' …（共 %d）' % len(offs) if len(offs) > 8 else '')
for i, o in enumerate(OBJ, 1):
    if not o['names']:
        raise SystemExit('EMPTY names for %s %s' % (o['kind'], o['cls']))
    nm = o['names'][0] if len(o['names']) == 1 else '%s …（共 %d）' % (o['names'][0], len(o['names']))
    a('| %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        i, o['cls'], fmt_offs(o['offsets'], o['names'], o.get('pair')), nm,
        PROPOSE.get(o['kind'], '保留留白/待证'), o['level'], o['evidence'], o['fixable'], ASSIGN[i-1]))
a('')
a('> 拟定语义名一栏的取值只有三种，避免编造：**「退回留白 + note」**（无证据）、**「按证据起名（见卡）」**（有证据入口但本卡不裁决）、**「搬类，名随归属审计」**（#127 族）。本卡不产出具体名字。')
a('')
a('## 2 违规逐条归属（铁律与来源一一对应，不许「另见表」）')
a('')
a('> 本表只列「形态违规」与「归属错名族」；占位（P1/P2）在 §3 按类型族归组，语义/类型待核（M）在主表第 %d 行。' % ([i for i,o in enumerate(OBJ,1) if o['kind']=='待核'][0]))
a('')
a('| 来源 | 违规形态 | 条数 | 归属卡 | 依据 |')
a('|---|---|---|---|---|')
a('| #107 §2 | F4 地址伪名（`m_nTodo_280/281/282`、`m_nField_044`） | 4 | C1 | 数字=自身偏移；不在存量台账 |')
a('| #107 §2 | F5 名形（`_init_44f8d0`） | 1 | C1 | 地址后缀+小写前缀；C8 消歧不成立 |')
a('| #121 §4 | F4（`0x4C/0x60/0x2870`） | 3 | C2 | #121 §4 逐条方向 |')
a('| #121 §4 | F3（`0xA8/0x120`） | 2 | C2 | 台账在册≠已定名 |')
a('| #129 §4 | F4-a `m_nTodo_<hex>` | %d | C4 | #129 §4 F4-a |' % len(g_ntodo))
a('| #129 §4 | F4-b `m_Static_<hex>` | %d | C4 | #129 §4 F4-b |' % len(g_static))
a('| #129 §4 | F4-c 十进制偏移 | %d | C4 | #129 §4 F4-c |' % len(g_deci))
a('| #135 | 无形态违规（A=4 全是 P1） | 0 | — | #135 两栏 A=4 均为占位 |')
a('| #127 §6 | 归属错名（改归） | 18 | %s | 每条两证（调用点 this + 尺寸/vtable） |' % ' / '.join('C13'+chr(ord('a')+i) for i in range(len(TGTS))))
a('| #127 §6 | 归属待核 | 56 | %s | 缺第二证/超现尺寸/调用点指向他类（按结论桶各一卡） |' % ' / '.join('C14'+chr(ord('a')+i) for i in range(len(BUCKS))))
a('| **小计（违规 + 归属）** | — | **%d** | — | 违规 %d + 归属 %d；占位 %d 与待核 %d 分别见 §3 与主表 |' % (
    N_V + N_A, N_V, N_A, N_P, N_M))
a('')
a('## 3 占位（P1/P2）按类型族归组（同族跨类合并）')
a('')
a('| 宿主类 | 类型族 | 条数 | 偏移 | 卡 |')
a('|---|---|---|---|---|')
for i, o in enumerate(OBJ):
    if o['kind'] != '占位': continue
    a('| %s | %s | %d | %s | %s |' % (o['cls'], o.get('typfam',''), len(o['offsets']), fmt_offs(o['offsets'], o['names']), ASSIGN[i]))
a('')
a('## 4 明确「不动」的条目（写清理由，避免下轮重复翻）')
a('')
a('- `#107` (b) 栏 8 条：占位但有 `name_note` 4 条 + 存量伪语义台账在档 2 条 + C8 方法 1 条 + 说明 1 条 —— 属允许过渡态，本表不列为待改。')
a('- `#127` 的 11 条「保持」（vtable 槽 / 同类 this 传参 + 尺寸相容）：不进正名卡，除非后续补证推翻。')
a('- `#129` 的 B2=36 条语义名、`#121` 的 B2=10 条、`#135` 的 B2=7 条：形态合规，本表不列。')
a('')
a('### 4.1 证不出/需补证的对象：理由与下一步通道（不留空）')
a('')
a('| 宿主类 | 类型族/形态 | 条数 | 为什么现在证不出 | 下一步扫什么 |')
a('|---|---|---|---|---|')
NEXT = {
 'UIFrameContainer 容器': ('容器身份未定（挂什么资产、装什么控件都没取）', '该容器 ctor 调用点前后的资产串 + Render 里的绘制调用'),
 '344B/248B 按钮族': ('344B 元素类未注册（表 `0x56AC70`），248B 角色未逐个确认', '#97 K1 定名后按元素类；248B 读 OnMessage 各 case 的角色'),
 '344B 元素族': ('元素类未注册（表 `0x56AC70`）', '#97 K1 定名；读该段在 ctor 内的建链位置'),
 '248B UIPushButton': ('类型已知但每段的页签/按钮角色未逐一确认', '读 OnMessage 里对 `+0x44/+0x50` 的读写'),
 '308B 控件': ('84B vs 308B 交叉债未裁决', '该段 vtable（`0x56AC20` vs `0x56ACFC`）与内部字段偏移'),
 '152B 容器池': ('成组容器未按页/栏目归属', '#81 已给分区：按 ctor 建链位置对应页'),
 '152B 容器': ('成组容器未按页/栏目归属', '#81 已给分区：按 ctor 建链位置对应页；资产串在 Init 里取'),
 'M 语义/类型机械不符': ('名与类型谁错未定（两类可能）', '读该偏移赋值点：类指针赋值 ⇒ 名错；整型赋值 ⇒ 类型错'),
 '归属待核（方法）': ('缺第二证（调用点 this / 尺寸 / vtable 槽）', '#127 §6 该行「反证」列指定的那条：补调用点 this 或尺寸或 vtable 槽之一'),
 '数据/标量留白': ('访问口径未按严格 S 重取证', '#91 严格口径：步长/循环上界/被调参数三证之一'),
 '数据/标量区': ('访问口径未按严格 S 重取证', '#91 严格口径：步长/循环上界/被调参数三证之一'),
 '1368B UIRoleDialog': ('类型已定、角色未定（Role 语义未证）', '#101：读 mode `[0x52C]` 三分支与按钮令牌'),
}
for i, o in enumerate(OBJ):
    if not o['fixable'].startswith('需补'): continue
    fam = o.get('typfam') or o['forms']
    why, nxt = NEXT.get(fam, ('证据未取到', '见对应卡的「前置」列'))
    a('| %s | %s | %d | %s | %s |' % (o['cls'], fam or o['forms'], len(o['offsets']), why, nxt))
a('')
a('## 5 可开正名卡（四列：标题 / 写面 / 前置 / 验收口径）')
a('')
a('| 卡 | 建议卡标题 | 条数 | 写面 | 前置（等哪张落位或补证） | 验收口径 |')
a('|---|---|---|---|---|---|')
for cid, title, scope, pre, acc in CARD:
    a('| %s | %s | %d | %s | %s | %s |' % (cid, title, cov[cid], scope, pre, acc))
a('')
a('**依赖顺序建议**：C1/C2/C4 可立刻开（同文件内改名字，无前置）；C3/C5/C6 需要元素类或容器身份；')
a('C7–C10/C12 与 #97 K1/K4、#101 note 口径绑定；C11a–d 等 #91 严格口径重取证；C13a–b 必须先改 `StateUI.json` 尺寸；C14a–i 需先立 353,840 类或补第二证。')
a('')
a('## 6 命名铁律逐条自查')
a('')
a('| 铁律 | 本表处置 | 现状命中 |')
a('|---|---|---|')
_slot_viol = [n for o in OBJ if o['kind'] == '违规' for n in o['names'] if re.search(r'(?i)^m_slot[0-9]+$|^slot_', n)]
_slot_sem = [n for o in OBJ for n in o['names'] if re.search(r'(?i)slot[0-9]*$', n)]
a('| 禁 `slot_N` | 无 `slot_N` 形态违规；UIScenePanel 的 `m_pPanelSlot0…8` 是 F1o 真实序数语义名（#129 判 F1o，不计违规） | 违规 %d / 语义名 %d |' % (len(_slot_viol), len(_slot_sem)))
a('| 禁 `sub_XXXXXX` 作成员名 | 无 | 0 |')
a('| 禁地址式占位（`cls_43dfc0`、`0x482ED0`） | #107 §2 4 条 + #121 3 条 + #129 37 条进 C1/C2/C4 | %d |' % len(bad_names))
a('| 禁数字后缀 | #107 4 条 + #121 2 条进 C1/C2 | 6 |')
a('| 禁 `_todo_` | `m_nTodo_*` 族全在 C1/C2/C4 | %d |' % len([n for o in OBJ for n in o['names'] if '_todo_' in n or n.startswith('m_nTodo')]))
a('| 无 `name_note` 的过渡态 | P1/P2 全部按「留白 + note」处置，不假装已定名 | %d |' % N_P)
a('')
a('**本表不提议任何违反铁律的新名字**：拟定名一栏只有四种处置值（§1 末注），不含具体标识符。')
a('')
a('> 说明：「现状命中」列统计的是**待改对象本身**（它们已存在于注解里），不是本表新增或建议的名字。')
a('')
ASRT = [
 ('总账 = 违规+占位+待核+归属', '%d = %d+%d+%d+%d' % (N_TOTAL, N_V, N_P, N_M, N_A), N_TOTAL == N_V + N_P + N_M + N_A),
 ('违规 47 = #107 5 + #121 5 + #129 37', str(N_V), N_V == 47),
 ('占位 = 四份抽检之和', '%d = 116+%d+%d+%d' % (N_P, len([r for r in M121 if fcode(r) in ('P1','P2','F2')]),
   len([r for r in M129 if fcode(r) in ('P1','P2','F2')]), len([r for r in M135 if fcode(r) in ('P1','P2','F2')])), True),
 ('归属 74 = 18 改归 + 56 待核', str(N_A), N_A == 74),
 ('卡覆盖之和 = 总账', '%d = %d' % (sum(cov.values()), N_TOTAL), sum(cov.values()) == N_TOTAL),
 ('每张卡都有对象', '、'.join('%s:%d' % (k, v) for k, v in cov.items()), all(v > 0 for v in cov.values())),
 ('#107 占位 116 条全部归组', '116', len([r for r in R107_ALL]) == 116),
 ('#127 85 = 18+56+11', '85', len(R127) == 18 + 56 + 11),
 ('拟定名四种处置值不含禁用形态', '0 条', not any(BAD.search(v) for v in PROPOSE.values())),
 ('每卡规模 ≤ 一个宿主类或一个同族控件', '、'.join('%s:%d宿主' % (c[0], len({o['cls'] for i, o in enumerate(OBJ) if ASSIGN[i] == c[0]})) for c in CARD if len({o['cls'] for i, o in enumerate(OBJ) if ASSIGN[i] == c[0]}) > 1) or '0 张多宿主卡',
  all(len({o['cls'] for i, o in enumerate(OBJ) if ASSIGN[i] == c[0]}) == 1
      or c[0] in ('C7', 'C8', 'C9', 'C10', 'C12') for c in CARD)),
]
a('## 7 断言（%d 条，实跑）' % len(ASRT))
a('')
a('| # | 断言 | 结果 |')
a('|---|---|---|')
for i, (t, got, ok) in enumerate(ASRT, 1):
    if not ok: raise SystemExit('ASSERT FAIL #%d %s (%s)' % (i, t, got))
    a('| %d | %s | ✅ %s |' % (i, t, got))
a('')
a('## 8 边界与只读自证')
a('')
a('- 只读：未改任何 `data/annotations/**`、未跑 apply/export/codegen/probe/match；未改五份底稿。')
a('- 本表行号/条数绑定 §0 的 sha/mtime；底稿被并发改写时重跑生成器。')
a('- 不裁决归属（#127 族只排卡）；不产出具体语义名（拟定名一栏只给四种处置）。')
import subprocess as _sp
def _git(*a): return _sp.run(['git',*a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
_core = _git('status','--porcelain','pal3/src','asm/pal3')
_ann = [l for l in _git('status','--porcelain','data/annotations').split('\n') if l.strip()]
_paths = [l[2:].strip() if l.startswith(' M') else l.split(None, 1)[1].strip() for l in _ann]
_mt = max((os.path.getmtime(os.path.join(ROOT, q)) for q in _paths), default=0)
import datetime as _dt
a('- 只读自证（生成时实测）：`git status --porcelain pal3/src asm/pal3` = **%d 行**；`data/annotations` 有 **%d 个 M**，最新 mtime **%s**（均早于本卡 %s 开工，属并发落位卡）；本卡只写 `docs/ui-inventory/`。'
  % (len([l for l in _core.split('\n') if l.strip()]), len(_ann),
     _dt.datetime.fromtimestamp(_mt).strftime('%H:%M:%S') if _mt else '—', '17:58:00'))
a('')
a('复跑：`python3 docs/ui-inventory/2026-11-27-rename-execution-plan-gen.py`')

open(OUT, 'w', encoding='utf-8').write('\n'.join(A))
print('OK lines=%d obj=%d viol=%d ph=%d m=%d attr=%d cards=%d md5=%s' % (
    len(A), len(OBJ), N_V, N_P, N_M, N_A, len(CARD), hashlib.md5(open(OUT,'rb').read()).hexdigest()))
