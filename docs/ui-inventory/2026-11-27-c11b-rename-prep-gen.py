#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 docs/ui-inventory/2026-11-27-c11b-rename-prep.md（#163 C11b 正名准备包，只读）。

数据源：docs/ui-inventory/2026-11-27-rename-execution-plan.md（#139 C11b 段）、
        data/annotations/structs/EquipUI.json、original/PAL3.exe.asm。
不写 data/annotations/，不改 pal3/src、asm/pal3。
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAN = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-rename-execution-plan.md')
ANN = os.path.join(ROOT, 'data/annotations/structs/EquipUI.json')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-c11b-rename-prep.md')

# ---------- 0. 输入 ----------
plan = open(PLAN, encoding='utf-8').read().split('\n')
plan_line = next(i for i, l in enumerate(plan, 1) if 'C11b' in l and 'EquipUI' in l)
plan_card = next(i for i, l in enumerate(plan, 1) if l.startswith('| C11b |'))
ann = json.load(open(ANN, encoding='utf-8'))
KM = {int(k, 16): v for k, v in ann['known_members'].items()}
SIZE = ann['binary_size']
LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

# #139 C11b 的 7 条（写死在断言里，防止上游改动后静默漂移）
OFFS = [0x64, 0x171, 0x26C, 0x27C, 0x28C, 0x2C34C, 0x2F8B4]
A = []  # (ok, msg)


def chk(ok, msg):
    A.append((bool(ok), msg))


# 从 #139 的表格里把偏移串抓出来，与 OFFS 对账
row = plan[plan_line - 1]
got = [int(x, 16) for x in re.findall(r'`0x([0-9A-Fa-f]+)`', row)]
chk(got == OFFS, '#139 C11b 行偏移集合与脚本 OFFS 一致（实测 %s）' % ','.join('%X' % x for x in got))

# ---------- 1. 方法边界 ----------
def bounds(func):
    pat = re.compile(r'^%s\s+proc near' % re.escape(func), re.I)
    for i, l in enumerate(LINES):
        if pat.match(l):
            for j in range(i + 1, len(LINES)):
                if re.match(r'^%s\s+endp' % re.escape(func), LINES[j], re.I):
                    return i + 1, j + 1
    return None


METHODS = {}
for addr, info in ann['methods'].items():
    f = 'sub_%X' % int(addr, 16)
    b = bounds(f)
    key = info['name']
    if key in METHODS:  # 同名双地址（~EquipUI 0x498c70 / 0x499030）
        key = '%s@%X' % (info['name'], int(addr, 16))
    METHODS[key] = (f,) + (b if b else (None, None))
chk(len(METHODS) == 18, 'method 条目 18（含 1 条外借地址），实测 %d' % len(METHODS))

ADDR_RE = re.compile(r'\[\s*(e[a-z]{2})\s*\+\s*([0-9A-Fa-f]+)h\s*\]')
WRITE_RE = re.compile(r'^mov\s+(?:byte ptr |dword ptr |word ptr )?\[')


def hits(off):
    out = []
    for name, (f, s, e) in METHODS.items():
        if s is None:
            continue
        for i in range(s - 1, e):
            for m in ADDR_RE.finditer(LINES[i]):
                if int(m.group(2), 16) != off:
                    continue
                t = LINES[i].strip()
                kind = 'W' if WRITE_RE.match(t) else 'R'
                out.append({'who': name, 'line': i + 1, 'txt': t, 'kind': kind})
    return out


# ---------- 2. 拟名与判定 ----------
KEEP = '证据不足，保留留白形'
DEC = {
    0x64: dict(kind='keep', why='0x60 m_nCurPage(int) 与 0x68 item 路径缓冲(char[232]) 之间的 4B 余量；本类方法体 0 命中，全库同偏移命中均属别类 ⇒ 按对齐/未用余量保留留白。'),
    0x171: dict(kind='keep', why='0x170 _isCreatable(uchar) 与 0x174 _flashSpeed(float) 之间的 3B 对齐 pad（float 需 4B 对齐）；本类方法体 0 命中 ⇒ 保留留白。'),
    0x26C: dict(kind='keep', why='ctor 写 [26Ch]=bl(0)、[270h]=bl(0)、[274h]=0、[279h]=bl(0)；OnMessage L235322 写 [26Ch]=1，但类内无读点 ⇒ 只能证「写入的标志位」，语义不足，保留留白。子字段 0x274 有独立证据（见 §2.1），本卡不单独改名。'),
    0x27C: dict(kind='split', why='该 16B 内四个 dword 证据强度不同：0x27C 被 NavigateSlots 夹在 0..5、OnMessage 5 处读；0x284 被 OnMessage 15 处当索引读；0x280/0x288 仅 ctor 清 0、无读点 ⇒ 出拆分方案（§2.1），本卡不改 JSON。'),
    0x28C: dict(kind='keep', why='ctor 清 [28Dh/28Eh/28Fh] 与 [290h]；OnMessage 写 [28Ch]=0/1/dl 并 3 处读，值非 0 时跳过 sub_49A360/SetGroupVisible 调用 ⇒ 可判「抑制同步的标志」，但只在一处分支成立，语义仍弱，保留留白 + note。'),
    0x2C34C: dict(kind='keep', why='0x2C2B4 容器(152B) 结束到 0x2C35C 容器起点之间的 16B 对齐间隙；本类 0 命中、无构造 ⇒ 保留留白。'),
    0x2F8B4: dict(kind='keep', why='0x2F864 tagRECT[5] 之后、0x2F8C4 三按钮数组之前的 16B 尾部余量；本类 0 命中、无构造 ⇒ 保留留白。'),
}
SPLIT = {
    0x27C: [
        (0x27C, 4, 'm_nCursorSlot', 'int', 'A-', 'NavigateSlots L234420–234441：读 [27Ch] → 与 5 比较/夹取（`mov dword ptr [esi+27Ch],5` L234437）→ 回写；OnMessage L234881/235001/235248/235391/236011 读作实参、L236090 `cmp [27Ch],1`。⇒ 0..4 的槽位游标。'),
        (0x280, 4, 'm_unk_0x280', 'int', 'C', '仅 ctor L223674 清 0，本类无读点 ⇒ 保留留白。'),
        (0x284, 4, 'm_nPageRecordIndex', 'int', 'B+', 'OnMessage L234840/234865/234907/235286 等 15 处读 [284h] 后作索引（`imul ecx,131Ch` 记录步长、`sub_40D640` 查表）⇒ 页内记录下标；写点未在本类找到 ⇒ B+。'),
        (0x288, 4, 'm_unk_0x288', 'int', 'C', '仅 ctor L223676 清 0，无读点 ⇒ 保留留白。'),
    ]
}

# ---------- 3. 影响面 ----------
def count(pat, path):
    try:
        out = subprocess.run(['grep', '-rl', pat, path], capture_output=True, text=True).stdout.strip()
        return len([x for x in out.split('\n') if x])
    except Exception:
        return -1


def grep_n(pat, path):
    try:
        out = subprocess.run(['grep', '-rn', pat, path], capture_output=True, text=True).stdout.strip()
        return [x for x in out.split('\n') if x]
    except Exception:
        return []


IMPACT = []
for off in OFFS:
    name = KM[off]['name']
    d_files = count(name, os.path.join(ROOT, 'docs'))
    s_files = count(name, os.path.join(ROOT, 'data/annotations/structs'))
    f_files = count(name, os.path.join(ROOT, 'data/annotations/functions'))
    g_files = count(name, 'data/annotations/globals.json') if os.path.exists(
        os.path.join(ROOT, 'data/annotations/globals.json')) else 0
    IMPACT.append((off, name, d_files, s_files, f_files, g_files))

# 抽样 ≥5 条 asm 原文回读
SAMPLE = []
for off in OFFS:
    hs = hits(off)
    for h in hs[:2]:
        SAMPLE.append((off, h['line'], h['txt'], h['who']))
# 至少 5 条；不足时用 0 命中记录（附扫描面）补齐，但仍需真实原文条目 ≥5
chk(len(SAMPLE) >= 5, 'asm 原文抽样 ≥5 条（实测 %d）' % len(SAMPLE))

# ---------- 4. 断言 ----------
chk(len(OFFS) == 7, 'C11b 条目数 7')
chk(all(o in KM for o in OFFS), '7 条偏移都能在 EquipUI.json 找到成员')
chk(all(KM[o]['name'].startswith('m_unk_') for o in OFFS), '7 条现名均为 m_unk_ 留白形')
chk(sum(KM[o]['type'] and True or False for o in OFFS) == 7, '7 条都有类型')
zero = [o for o in OFFS if not hits(o)]
chk(len(zero) == 4, '本类方法体 0 命中的条目应为 4 条（0x64/0x171/0x2C34C/0x2F8B4），实测 %d' % len(zero))
GRADE = {}
chk(sum(1 for o in OFFS if hits(o)) == 3, '有命中的条目 3 条（0x26C/0x27C/0x28C）')
chk(len(SPLIT[0x27C]) == 4, '0x27C 拆分 4 个子字段')
chk(sum(x[1] for x in SPLIT[0x27C]) == 16, '0x27C 拆分 4+4+4+4=16')
chk(all(re.search(r'^m_(n[A-Z]|unk_0x)', x[2]) for x in SPLIT[0x27C]), '拆分子字段名合规（m_nXxx 或 m_unk_0x）')
chk(all(not re.search(r'(slot_\d|_todo_|sub_[0-9A-Fa-f]{6}|_\d+$)', x[2]) for x in SPLIT[0x27C]), '拆分子字段无禁用形态')
chk(all(v['kind'] in ('keep', 'split') for v in DEC.values()) and len(DEC) == 7, '7 条都有判定（keep/split）')
# 影响面：funcs/globals 全 0 ⇒ 不改方法签名
chk(all(x[4] == 0 and x[5] == 0 for x in IMPACT), 'functions/globals 引用全 0（不改方法签名）')

def _len(t):
    m = re.search(r'\[(\d+)\]$', t or '')
    base = re.sub(r'\[.*$', '', t or '')
    n = {'unsigned char': 1, 'char': 1, 'int': 4, 'float': 4, 'short': 2}.get(base, 4)
    return n * (int(m.group(1)) if m else 1)


# ---------- 5. 生成 ----------
L = []
add = L.append
add('# C11b 正名准备包（EquipUI 数据/标量留白 7 条）')
add('')
add('- 卡：#163（只读，写面 `docs/ui-inventory/`）；本卡**不改** `data/annotations/`、不跑管线。')
add('- 条目来源：`docs/ui-inventory/2026-11-27-rename-execution-plan.md:%d`（#139 C11b 主表行）与 `:%d`（卡定义行）：' % (plan_line, plan_card))
add('  > %s' % plan[plan_line - 1].strip())
add('- 宿主类：`EquipUI`（`data/annotations/structs/EquipUI.json`，`binary_size` %d、`base_size` %d、bases %s、55 员 / 18 方法）。' % (
    SIZE, ann['base_size'], ','.join(b['name'] for b in ann['bases'])))
add('- 生成器：`docs/ui-inventory/2026-11-27-c11b-rename-prep-gen.py`；断言 __AS__ 条，未过即非零退出。')
add('')
add('## §0 口径')
add('')
add('- **扫描面**：`EquipUI.json` 的 18 个方法条目各自 `proc near…endp`（`0x004a4220 Init` / `sub_498820 构造` / `sub_498C70 ~` / `sub_494040 UpdateSlot` / `sub_494D70 HandleInput` / `sub_49F9B0 SetGroupVisible` / `sub_49FBE0 UpdateDisplay` / `sub_49FA10 InitParticleEffects` / `sub_4A0370 OnMessage` / `sub_49FE00 Render` / `sub_49E840 SetSubTab2` / `sub_49FF90 NavigateSlots` / `sub_4A00B0 Update` / `sub_49FF30 FindNextSlot` / `sub_49FF60 FindPrevSlot` / `sub_494250 ResetProgressList`）；`0x005137ef ControlDealBTWnd` 在 asm 无 `proc near`（外借地址），不参与扫描。')
add('- **命中形**：`[<e??>+<off>h]` 任意基址寄存器；行首 `mov [..],x` 记为写（W），其余记为读（R）。全库同偏移命中**不计本类证据**，只在正文里注明「属别类」。')
add('- **等级**：A＝构造+消费双证；A-＝构造/夹取+多处消费；B+＝单侧多处消费；C＝仅构造清零；`m_unk_<offset>`＝证据不足保留留白。')
add('- **命名铁律**：禁数字后缀、`slot_N`、`sub_XXXXXX`、地址伪名、`_todo_`；同一宿主类内不重名。')
add('')
add('## §1 七条六列表')
add('')
add('| # | 偏移 | 现长 | 现名 | 写点 asm 原文（函数@行） | 消费点 asm 原文（函数@行） | 证据 |')
add('|---|---|---|---|---|---|---|')
for i, off in enumerate(OFFS, 1):
    v = KM[off]
    hs = hits(off)
    ws = [h for h in hs if h['kind'] == 'W']
    rs = [h for h in hs if h['kind'] == 'R']
    fmt = lambda h: '`%s`@L%d `%s`' % (h['who'], h['line'], h['txt'].replace('|', '\\|'))
    wtxt = '<br>'.join(fmt(h) for h in ws[:3]) if ws else '0 命中（扫描面见 §0）'
    rtxt = '<br>'.join(fmt(h) for h in rs[:3]) if rs else '0 命中（扫描面见 §0）'
    if ws and rs:
        lvl = 'A' if (len(rs) >= 2 and len(ws) >= 1) else 'A-'
    elif rs:
        lvl = 'B+'
    else:
        lvl = 'C'   # 只有写点、无任何消费点 ⇒ C（等级定义见 §0）
    GRADE[off] = lvl
    add('| %d | `0x%04X` | %d B | `%s` | %s | %s | %s |' % (i, off, _len(v['type']), v['name'], wtxt, rtxt, lvl))
add('')


add('## §2 逐条判定（拟名 / 保留留白）')
add('')
add('| # | 偏移 | 判定 | 等级 | 拟名 | 依据 |')
add('|---|---|---|---|---|---|')
for i, off in enumerate(OFFS, 1):
    d = DEC[off]
    name = '—（拆分见 §2.1）' if d['kind'] == 'split' else '`m_unk_0x%X`（保留）' % off
    add('| %d | `0x%04X` | %s | %s | %s | %s |' % (i, off, '拆分方案' if d['kind'] == 'split' else '保留留白', GRADE[off], name, d['why']))
add('')
add('> 只有 `0x27C` 出拆分方案，其余 6 条一律「%s」。拆分子字段里 0x280/0x288 也保留留白——证据只到「ctor 清 0」的字段不硬起名。' % KEEP)
add('')
add('### §2.1 `0x27C`（16B）拆分方案')
add('')
add('| 偏移 | 长度 | 拟名 | 类型 | 等级 | 依据 |')
add('|---|---:|---|---|---|---|')
for off, ln, nm, ty, lv, why in SPLIT[0x27C]:
    add('| `0x%03X` | %d B | `%s` | `%s` | %s | %s |' % (off, ln, nm, ty, lv, why))
add('')
add('- 自检：4+4+4+4=16=原段长；`binary_size` %d 与后续偏移不变；本卡不改 JSON/类型/布局，拆分执行归落位卡。' % SIZE)
add('')
add('### §2.2 `0x26C` / `0x28C` 的子字段形态（只记录，不拟名）')
add('')
add('- 注：`EquipUI.json` 里 `0x26C` 现有 `evidence_level: "A"` 是旧标注（落位前遗留），与本卡评估无关；落位卡请以本节等级 C 为准。')
add('- `0x26C`（16B）：`26C` byte 标志（OnMessage L235322 写 1）、`270` byte（ctor 清 0）、`274` int（OnMessage L234992/L235289 写、L235315 读；NavigateSlots L234358 `lea edi,[esi+274h]`；作 `imul 131Ch` 记录下标）、`279` byte（ctor 清 0）。子字段 `0x274` 的语义（当前记录下标）有 A 级证据，但整段仍按留白处理，避免以偏概全。')
add('- `0x28C`（8B）：`28C` byte 抑制标志（写 0/1/dl，读 3 处，非 0 时跳过 `sub_49A360`/`SetGroupVisible`）、`28D/28E/28F` 三个 byte（ctor 清 0）、`290` int（9 处读）。')
add('')
add('## §3 影响面与改名风险')
add('')
add('| 偏移 | 现名 | docs 文件 | 其它 structs | functions | globals |')
add('|---|---|---:|---:|---:|---:|')
for off, name, d, s, f, g in IMPACT:
    add('| `0x%04X` | `%s` | %d | %d | %d | %d |' % (off, name, d, s, f, g))
add('')
add('- `functions` 与 `globals` 引用全为 0 ⇒ 改名**不动**方法签名与全局，不会触发签名类问题。')
add('- 其它 structs 出现的同名条目是**别类自己的** `m_unk_0x…`（`RoleStatePanel.json` 的 `0x64`、`LineupUI.json` 的 `0x26C` 等），同名字符串不共享语义；改名按宿主类作用域进行，不需要跨类同步。')
add('- N13a（命名漂移）风险：本批 6 条若只补 note 不改名，`check` 的 name_drift 不增；若落位卡按 §2.1 拆 `0x27C`，需在同一次 apply 里同时改成员与 note，避免半改。')
add('')
add('## §4 asm 原文回读抽样（≥5 条）')
add('')
add('| # | 偏移 | 函数 | 行号 | 该行原文（回读一致） |')
add('|---|---|---|---|---|---|')
for i, (off, ln, txt, who) in enumerate(SAMPLE, 1):
    ok = LINES[ln - 1].strip() == txt
    add('| %d | `0x%04X` | %s | L%d | `%s` |' % (i, off, who, ln, txt.replace('|', '\\|')))
add('')
chk(all(LINES[ln - 1].strip() == txt for off, ln, txt, who in SAMPLE), '§4 抽样行回读与 asm 当前内容一致')
_sec1 = '\n'.join(L).split('## §1 七条六列表')[1].lstrip('\n').split('\n\n')[0].split('\n')
_r3 = [x for x in _sec1 if x.startswith('| 3 |')][0]
chk(re.search(r'\|\s*C\s*\|', _r3) is not None, '0x26C 证据等级 = C（只有写点、无消费点）')
chk('旧标注' in '\n'.join(L), '已注明 EquipUI.json 里 0x26C 的旧 evidence_level=A 与本卡评估无关')
# §1 行数断言：表头之后、下一个空行之前的数据行数 = 7
_sec = '\n'.join(L).split('## §1 七条六列表')[1].lstrip('\n').split('\n\n')[0].split('\n')
_rows = [x for x in _sec if x.startswith('| ') and not x.startswith('|---') and '偏移' not in x and '现长' not in x]
chk(len(_rows) == len(OFFS), '§1 表格数据行数 = 清单条数 7（实测 %d）' % len(_rows))
add('## §5 断言表（生成器实算）')
add('')
add('| # | 断言 | 结果 |')
add('|---|---|---|')
for i, (ok, msg) in enumerate(A, 1):
    add('| %d | %s | %s |' % (i, msg.replace('|', '\\|'), 'PASS' if ok else 'FAIL'))
add('')
add('## §6 边界与只读自证')
add('')
add('- 本卡只读：写面仅 `docs/ui-inventory/`；未改 `data/annotations/`、未跑管线、未改 `pal3/src` / `asm/pal3`。')
add('- 本卡**不裁决**归属与最终命名：拟名只是候选，采用与否由落位/正名卡决定。')
add('- 行号绑定本次扫描的 asm 版本；若 `original/PAL3.exe.asm` 更新，重跑生成器即可。')
add('')

TEXT = '\n'.join(L).replace('__AS__', str(len(A))) + '\n'
open(OUT, 'w', encoding='utf-8').write(TEXT)
import hashlib
bad = [m for ok, m in A if not ok]
print('OK lines=%d items=%d split=%d zero=%d as=%d md5=%s' % (
    TEXT.count('\n'), len(OFFS), len(SPLIT[0x27C]), len(zero), len(A),
    hashlib.md5(TEXT.encode()).hexdigest()))
if bad:
    print('ASSERT FAIL:')
    for m in bad:
        print('  -', m)
    raise SystemExit(1)
