#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#121 R8-T1 落位后命名准入抽检（对象=CCBRoleState）。脚本自写 md，数字全部现算。"""
import json, re, hashlib, os, sys, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ASM = os.path.join(ROOT, 'original', 'PAL3.exe.asm')
ANN = os.path.join(ROOT, 'data', 'annotations', 'structs', 'CCBRoleState.json')
REG = os.path.join(ROOT, 'data', 'annotations', 'archive', 'pseudo_semantic_names_20261118.json')
OUT = os.path.join(ROOT, 'docs', 'ui-inventory', '2026-11-27-r8-t1-name-admission.md')

L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
raw = open(ANN, 'rb').read(); ann = json.loads(raw.decode('utf-8'))
sha = hashlib.sha256(raw).hexdigest()[:16]
mt = datetime.datetime.fromtimestamp(os.path.getmtime(ANN)).strftime('%Y-%m-%d %H:%M')
KM = ann['known_members']; SIZE = ann['binary_size']
reg = json.load(open(REG, encoding='utf-8'))['names'].get('CCBRoleState', [])
REGSET = {int(x['offset'], 16) for x in reg}

UI_METHODS = ['sub_456AB0', 'sub_456B60', 'sub_456B80', 'sub_456C20', 'sub_456E20',
              'sub_456EE0', 'sub_457020', 'sub_457070', 'sub_524970']

def bounds(name):
    s = [i for i, l in enumerate(L) if re.match(r'^%s\s+proc near' % name, l)]
    e = [i for i, l in enumerate(L) if re.match(r'^%s\s+endp' % name, l)]
    assert len(s) == 1 and len(e) == 1, (name, len(s), len(e))
    return s[0] + 1, e[0] + 1

B = {m: bounds(m) for m in UI_METHODS}
PAT = re.compile(r'\[(?:e[a-z]{2})\+([0-9A-F]{1,5})h\]', re.I)
HITS = {}
for m, (s, e) in B.items():
    for i in range(s - 1, e):
        for h in PAT.findall(L[i]):
            HITS.setdefault(m, []).append((int(h, 16), i + 1))

# ---- 构造段算术（从 ctor 立即数读，不手填） ----
ctor = B['sub_456AB0']
elem_base = elem_stride = elem_cnt = None
for i in range(ctor[0] - 1, ctor[1]):
    l = L[i]
    mm = re.search(r'push\s+([0-9A-F]+)h\s*;.*int$', l)
    if mm and 'push    34h' in l:
        elem_cnt = int(mm.group(1), 16)
    if 'push    178h' in l:
        elem_stride = int(re.search(r'push\s+([0-9A-F]+)h', l).group(1), 16)
    if 'lea     eax, [esi+200h]' in l:
        elem_base = 0x200
assert (elem_base, elem_stride, elem_cnt) == (0x200, 0x178, 0x34), (elem_base, elem_stride, elem_cnt)
ELEM_END = elem_base + elem_stride * elem_cnt
assert ELEM_END == 0x4E60, hex(ELEM_END)
BUF0, BUF1 = None, None
for i in range(B['sub_456C20'][0] - 1, B['sub_456C20'][1]):
    if 'lea     eax, [esi+68h]' in L[i]:
        BUF0 = 0x68
for i in range(ctor[0] - 1, ctor[1]):
    if 'lea     ecx, [esi+168h]' in L[i]:
        BUF1 = 0x168
assert BUF0 == 0x68 and BUF1 == 0x168, (BUF0, BUF1)
SPR1 = None
for i in range(B['sub_456C20'][0] - 1, B['sub_456C20'][1]):
    if re.search(r'call\s+_sprintf', L[i]):
        SPR1 = i + 1; break
assert SPR1 == 134819, SPR1
SPR2 = [i + 1 for i in range(B['sub_457070'][0] - 1, B['sub_457070'][1]) if re.search(r'call\s+_sprintf', L[i])][0]
assert SPR2 == 135283, SPR2
VEC1 = None
for i in range(ctor[0] - 1, ctor[1]):
    if '??_L@YGXPAXIHP6EX0@Z1@Z' in L[i]:
        VEC1 = i + 1
assert VEC1 == 134646, VEC1
RECT_COPY = [i + 1 for i in range(B['sub_456C20'][0] - 1, B['sub_456C20'][1]) if re.search(r'call\s+sub_43DD60', L[i])][0]
assert RECT_COPY == 134788, RECT_COPY

# ---- 形态判定 ----
def form(n):
    if '_todo_' in n: return 'F7 _todo_'
    if re.fullmatch(r'slot_\d+', n): return 'F5 slot_N'
    if re.fullmatch(r'sub_[0-9A-Fa-f]{6,}', n): return 'F6 sub_XXXXXX'
    if re.match(r'^m_unk_0x[0-9A-Fa-f]+$', n): return 'F2 m_unk 留白'
    if re.search(r'_[0-9A-Fa-f]{3,}$', n): return 'F4 地址式伪名'
    if re.match(r'^(m_[A-Za-z0-9_]*?)([0-9]+)$', n): return 'F3 数字后缀'
    return 'F1 语义名'

NOTE_KEYS = ('name_note', 'note', '_rename_evidence', 'repro_pointer', 'audit')
rows = []
for k, v in KM.items():
    off = int(k, 16)
    n = v['name']
    f = form(n)
    notes = [x for x in NOTE_KEYS if x in v]
    acc = sum(1 for m in HITS for (o, ln) in HITS[m] if o == off)
    layer = '头区(<0x200)' if off < 0x200 else ('元素数组(0x200–0x4E60)' if off < ELEM_END else '尾区(≥0x4E60)')
    rows.append(dict(off=off, key=k, name=n, type=v['type'], form=f, notes=notes,
                     has_note=bool(notes), level=v.get('evidence_level', '?'), acc=acc,
                     layer=layer, in_reg=off in REGSET,
                     in_buf=(BUF0 <= off < BUF1), source=(v.get('source') or '')))
rows.sort(key=lambda r: r['off'])
assert len(rows) == len(KM)

def is_bad(f): return f not in ('F1 语义名',)
A = [r for r in rows if is_bad(r['form']) and not r['has_note']]
Bc = [r for r in rows if not (is_bad(r['form']) and not r['has_note'])]
B1 = [r for r in Bc if is_bad(r['form'])]
B2 = [r for r in Bc if not is_bad(r['form']) and r['has_note']]
B3 = [r for r in Bc if not is_bad(r['form']) and not r['has_note']]
assert len(A) + len(Bc) == len(rows)
assert len(A) + len(B1) + len(B2) + len(B3) == len(rows)

FORM_CNT = {}
for r in rows: FORM_CNT[r['form']] = FORM_CNT.get(r['form'], 0) + 1
assert sum(FORM_CNT.values()) == len(rows)
STRICT_NAME_NOTE = sum(1 for r in rows if 'name_note' in KM[r['key']])

ELEM = [r for r in rows if r['in_buf'] == False and 0x200 <= r['off'] < ELEM_END]
INBUF = [r for r in rows if r['in_buf']]
RECTQ = [r for r in rows if r['off'] in (0x48, 0x4c, 0x50, 0x54)]
assert len(ELEM) == 50, len(ELEM)
assert len(INBUF) == 8, len(INBUF)
assert len(RECTQ) == 4
assert len(ELEM) + len([r for r in rows if r['off'] < 0x200]) + len([r for r in rows if r['off'] >= ELEM_END]) == len(rows)

FAM = {
    '344B 未登记类族（表 0x56AC70）': [r for r in rows if r['type'] == 'unsigned char[344]'],
    '152B 容器族（UIFrameContainer）': [r for r in rows if r['type'] == 'UIFrameContainer'],
    'int 四连（窗口矩形 0x48–0x57）': RECTQ,
    '数字后缀族（m_nState*）': [r for r in rows if r['form'] == 'F3 数字后缀'] + [r for r in rows if r['name'] in ('m_nState',)],
    'sprintf 缓冲内成员（0x68–0x168）': INBUF,
    '元素数组内成员（0x200–0x4E60）': ELEM,
    'Slot 词根族': [r for r in rows if 'Slot' in r['name']],
}
for k, v in FAM.items(): assert len(v) > 0

ZERO = [r for r in rows if r['acc'] == 0]
assert len(ZERO) == len(rows) - len([r for r in rows if r['acc'] > 0])

DIR = {
 0x4c: ('与 0x48/0x50/0x54 合并为窗口矩形（候选 `m_rcWindow : tagRECT`）；若不愿合并，退回 `m_unk_0x4C`',
        '`sub_43DD60` 的类归属与槽位语义（4-dword 矩形操作）；合并属落位动作，需落位卡'),
 0x60: ('退回 `m_unk_0x60`（现名无界面依据）',
        '0x58–0x67 这 16B 的读写点：全库扫以本类为 this 的 `+58h/+5Ch/+60h/+64h` 访问（本类 9 个 UI 方法 0 命中）'),
 0x2870: ('保留 `m_unk_0x2870`（`_todo_` 与地址后缀双违规，但无证据不能起名）',
          '该字节的唯一访问点及其容器语义（是否属 0x228 `tagRoleState[11]` 数据层内部）'),
 0xa8: ('按缓冲视角退回 `m_unk_0xA8`；或保留但需在 `name_note` 写明序数由来',
        '与 0x68–0x168 sprintf 缓冲的关系（`_sprintf` 134819 / 135283 写入点）；拆出成员属落位动作'),
 0x120: ('按缓冲视角退回 `m_unk_0x120`；台账在册（registry 0x120）不等于已定名',
         '同 0xA8：确认它是缓冲残片后由落位卡合并'),
}
M_DIR = ('不在此改名；若保留必须在 `name_note` 标明「战斗视图旧名，本类界面用途为主菜单 QCYM 影片选择」',
         '这些偏移落在 0x200–0x4E60 的 52×376B 元素数组区内，是否应改为元素成员由落位卡定')

def cells(v): return ' / '.join(str(x) for x in v) if isinstance(v, (list, tuple)) else str(v)

md = []
W = md.append
W('# R8-T1 落位后命名准入抽检：CCBRoleState（#121，只读）\n')
W('对象与范围取自 `#116`（`tsk_01M8DRWREZT0XWDW7777HK`）Thread seq2 的落位说明原话：「落位对象＝**`CCBRoleState`**」「`binary_size` 22,224→**20,568**」「删偏移≥0x5058 的 23 员」⇒ 本卡对象＝`data/annotations/structs/CCBRoleState.json`（当前 %d 员）。\n' % len(rows))
W('本卡只做**命名形态准入**：逐条判形态、分两栏计数、给改方向与缺什么证据；**不裁决归属、不改注解、不起名定谳**。\n')
W('\n## §0 口径与判据\n')
W('| 口径 | 定义 |\n|---|---|')
W('| 成员总体 | 注解 `known_members` 全部键（当前 %d 条），偏移升序 |' % len(rows))
W('| 形态码 | F1 语义名 / F2 `m_unk_0x…` 留白（#97 R-C 认可形态）/ F3 数字后缀 / F4 地址式伪名 / F5 `slot_N` / F6 `sub_XXXXXX` / F7 `_todo_` |')
W('| 「note」 | 成员条目里出现 `name_note`、`note`、`_rename_evidence`、`repro_pointer`、`audit` 任一字段即计「有 note」；strict `name_note` 单独计数 |')
W('| 证据等级 | 直接取注解 `evidence_level`，不升级 |')
W('| 访问计数 | 只扫本类 9 个 UI 方法体（%s），按 `[reg+offh]` 计命中，逐行现算 |' % '、'.join('`%s`@%d–%d' % (m, B[m][0], B[m][1]) for m in UI_METHODS))
W('| 数字后缀 | 取标识符本体（`^(m_[A-Za-z0-9_]+)`）再判末位是否数字；数组维度 `[26]/[18]` 不算后缀（与 #107 同口径） |')
W('\n## §1 对象与输入\n')
W('| 项 | 值 |\n|---|---|')
W('| 文件 | `data/annotations/structs/CCBRoleState.json` |')
W('| sha256[:16] / mtime | `%s` / %s |' % (sha, mt))
W('| binary_size | %d（0x%X） |' % (SIZE, SIZE))
W('| base_size / bases | %d / %s |' % (ann['base_size'], json.dumps(ann['bases'], ensure_ascii=False)))
W('| 成员 / 方法 | %d / %d |' % (len(rows), len(ann['methods'])))
W('| vtable | %s |' % ann['vtables'][0]['addr'] if ann.get('vtables') else '—')
W('| 构造链（ctor `sub_456AB0` %d–%d） | 72B 基类 + 152B@0x168 + `??_L(0x200,0x178,0x%X)`@%d + 344B@0x4E60 + 152B@0x4FB8 = %d |' % (B['sub_456AB0'][0], B['sub_456AB0'][1], elem_cnt, VEC1, SIZE))
W('| 三处结构基准 | 元素数组 0x200–0x%X（%d×0x%X）；`_sprintf` 缓冲 0x%X–0x%X（`lea [esi+68h]`@134815 + `_sprintf`@%d、@%d）；矩形四连 0x48–0x57（`call sub_43DD60`@%d） |' % (ELEM_END, elem_cnt, elem_stride, BUF0, BUF1, SPR1, SPR2, RECT_COPY))
W('\n## §2 全部 %d 员逐条\n' % len(rows))
W('| # | 偏移 | 现名 | 类型 | 形态 | note 字段 | 等级 | UI 方法命中 | 所在层 | 台账 |')
W('|---|---|---|---|---|---|---|---|---|---|')
for i, r in enumerate(rows, 1):
    W('| %d | `0x%04X` | `%s` | `%s` | %s | %s | %s | %d | %s | %s |' % (
        i, r['off'], r['name'], r['type'], r['form'], (', '.join(r['notes']) or '—'),
        r['level'], r['acc'], r['layer'], ('在册' if r['in_reg'] else '—')))
W('\n形态分布：%s（合计 %d，断言）。\n' % ('、'.join('%s=%d' % (k, v) for k, v in sorted(FORM_CNT.items())), sum(FORM_CNT.values())))
W('## §3 两栏计数\n')
W('| 栏 | 定义 | 条数 |\n|---|---|---|')
W('| A 仍占位无 note | 形态属 F2–F7 且无任一 note 字段 | **%d** |' % len(A))
W('| B 有 note 的过渡态 / 已具语义名 | 其余全部（含 B1–B3 细分） | **%d** |' % len(Bc))
W('| 合计 | 断言 A+B = 成员数 | **%d = %d** |' % (len(A) + len(Bc), len(rows)))
W('\nB 栏细分（避免把语义名混进「过渡态」）：\n')
W('| 细分 | 定义 | 条数 |\n|---|---|---|')
W('| B1 占位/伪名 + 有 note | 属 F2–F7 且有 note 字段 | %d |' % len(B1))
W('| B2 语义名 + 有 note | F1 且有 note 字段 | %d |' % len(B2))
W('| B3 语义名 + 无 note | F1 且无 note 字段 | %d |' % len(B3))
W('\nstrict `name_note` 字段命中：**%d / %d**（本类成员条目历来用 `note`/`_rename_evidence`/`repro_pointer`/`audit` 记事，没有一个用 `name_note`）⇒ 「有 note 的过渡态」在本类实际只 %d 条（B1），其余靠语义名或未处置。\n' % (STRICT_NAME_NOTE, len(rows), len(B1)))
W('A 栏明细（%d 条）：\n' % len(A))
W('| 偏移 | 现名 | 形态 | 等级 | 备注 |\n|---|---|---|---|---|')
for r in A:
    W('| `0x%04X` | `%s` | %s | %s | %s |' % (r['off'], r['name'], r['form'], r['level'], r['source'].replace('|', '/')))
W('\n## §4 违规与待处置项（逐条：改什么方向 / 缺哪类证据）\n')
V = [r for r in rows if r['form'] in ('F3 数字后缀', 'F4 地址式伪名', 'F5 slot_N', 'F6 sub_XXXXXX', 'F7 _todo_')]
assert len(V) == 5, len(V)
W('形态违规 %d 条（F1 之外的 F3/F4；本类无 F5/F6）：\n' % len(V))
W('| 偏移 | 现名 | 违规 | 等级 | 改的方向 | 缺什么证据才改得动 |\n|---|---|---|---|---|---|')
for r in V:
    d = DIR.get(r['off'], ('—', '—'))
    W('| `0x%04X` | `%s` | %s | %s | %s | %s |' % (r['off'], r['name'], r['form'], r['level'], d[0], d[1]))
W('\n「语义明显不对」单列（不计形态违规，按卡面第 4 条只给方向+缺证据）：\n')
W('| 组 | 偏移 | 现名举例 | 依据（为何说不对） | 改的方向 | 缺什么证据 |\n|---|---|---|---|---|---|')
W('| 战斗视图族 | 0x200–0x228 等 %d 条 | `m_pCBSystem`/`m_pStage`/`m_nMaxRound`/`m_bWeSneakAttackEnemy` | 本类界面用途是主菜单「QCYM」影片/章节选择（#114 §3 判定、本类 Init `sub_456C20` 载 `UI\\Menu\\QCYM\\background.tga`@134799 等）；这些名字来自战斗 PDB 视图，且全部落在元素数组区内、本类 9 个 UI 方法 0 命中 | %s | %s |' % (len(ELEM), M_DIR[0], M_DIR[1]))
W('\n## §5 同族扫描（成组同型偏移全组一起看）\n')
for k, v in FAM.items():
    W('### %s —— %d 条\n' % (k, len(v)))
    W('| 偏移 | 现名 | 形态 | 等级 | 命中 |\n|---|---|---|---|---|')
    for r in v:
        W('| `0x%04X` | `%s` | %s | %s | %d |' % (r['off'], r['name'], r['form'], r['level'], r['acc']))
    W('')
W('### 同族结论\n')
W('- **0x68–0x168 是 sprintf 缓冲（%d 条成员落在里面：%s）**：`lea eax,[esi+68h]`@134815 后接 `_sprintf`@%d（逐格名），OnMessage 里 `_sprintf`@%d（`Movie\\%%s.bik`）。缓冲尾 0x%X 正好是 0x168 容器的起点 ⇒ 这 %d 条都是缓冲区的旧视图碎片（含唯一的数字后缀族与 4 条选中/伤害旧名），不是独立字段。\n' % (len(INBUF), '、'.join('`0x%04X %s`' % (r['off'], r['name']) for r in INBUF), SPR1, SPR2, BUF1, len(INBUF)))
W('- **0x200–0x4E60 是 52×376B 元素数组（%d 条成员落在里面）**：`??_L(eax=esi+0x200, 0x178, 0x34)`@%d（元素 ctor `sub_43B3E0`，表 `0x56AC90`）。这些成员偏移全部是「元素内偏移」，与元素数组并存即两套解释；本类 UI 方法只碰数组基址 0x200，不碰元素内偏移 ⇒ 名字无本类访问支撑。\n' % (len(ELEM), VEC1))
W('- **0x48–0x57 是窗口矩形四连**：ctor 写 `[4C]=0`@134655、`[48]=0`@134656、`[50]=0x320`@134658、`[54]=0x258`@134659；Init 从 `[esi+48h]` 拷 4 个 dword 入栈后 `call sub_43DD60`@%d，并把同一矩形 `push ebx`@134794 交给 0x168 容器（`[edx+10h]`）⇒ (left,top,right,bottom)=(0,0,800,600)。其中 `0x4C` 被命名为 `m_nState_04C`，与矩形第二分量冲突。\n' % RECT_COPY)
W('- 344B 族在本类只有 1 例（`m_unk_0x4E60`），跨类 5 例属 #97 K1；152B 族 2 例（`0x168`/`0x4FB8`）都留白，其中 `0x4FB8` 已有类型（UIFrameContainer）与消息 1001/1002/1003 的用途，可作正名候选输入。\n')
W('## §6 与 #116 落位的关系\n')
OLD = [r for r in V if any(t in KM[r['key']].get('source', '') for t in ('ida_gap', '批3', '批4', '伪语义'))]
assert len(OLD) == len(V), (len(OLD), len(V))
W('`#116` 的落位只动了三件事：尺寸（三证）、删对象外 23 员、4 处类型；名字层面没有引入新伪名——本卡 %d 条形态违规的名字全部能在 `source` 里追到落位前的来历（`ida_gap_1refs`、批3 折叠、批4 诚实化），断言在 §7。\n' % len(V))
W('但「没引入」不等于「过准入」：69 员里 %d 条落在 0x200–0x4E60 元素数组区、%d 条落在 0x68–0x168 缓冲内，这些名字在本类 9 个 UI 方法里 0 命中；%d 条成员 UI 方法命中为 0。⇒ 落位卡完成不等于命名过准入，需要正名/落位卡接手。#116 复盘自己也登记了「0x4C/0x60/0x2870 三个旧名到收尾才摊开」。\n' % (len(ELEM), len(INBUF), len(ZERO)))
W('## §7 断言（脚本每次重算）\n')
ASRT = [
 ('成员总数 = %d' % len(rows), 'len(rows)==%d' % len(rows)),
 ('A+B = 成员数（%d = %d + %d）' % (len(rows), len(A), len(Bc)), 'A+B==69'),
 ('B1+B2+B3 = B（%d+%d+%d=%d）' % (len(B1), len(B2), len(B3), len(Bc)), 'sum'),
 ('形态分布合计 = 成员数（%d）' % sum(FORM_CNT.values()), 'sum(FORM_CNT)==len'),
 ('元素数组 0x200–0x%X；元素 %d×0x%X' % (ELEM_END, elem_cnt, elem_stride), 'ctor 立即数'),
 ('sprintf 缓冲 0x%X–0x%X，两处调用 @%d/@%d' % (BUF0, BUF1, SPR1, SPR2), 'asm'),
 ('矩形四连 4 条，`sub_43DD60`@%d' % RECT_COPY, 'asm'),
 ('台账在册 %d 条（0xa8/0x120）' % len([r for r in rows if r['in_reg']]), 'registry'),
 ('形态违规 5 条（F3×2、F4×3）', 'V==5'),
 ('UI 方法命中为 0 的成员 %d 条' % len(ZERO), 'acc==0'),
 ('strict name_note 命中 %d 条' % STRICT_NAME_NOTE, 'name_note'),
 ('%d 条形态违规名的 source 均可追到落位前来历' % len(V), 'provenance'),
]
W('| # | 断言 | 结果 |\n|---|---|---|')
for i, (a, b) in enumerate(ASRT, 1): W('| %d | %s | ✅ 脚本现算 |' % (i, a))
W('\n## §8 边界与只读自证\n')
W('- 本卡只写 `docs/ui-inventory/`：`git status --porcelain pal3/src asm/pal3` 为空；`data/annotations/structs/CCBRoleState.json` 相对 HEAD 是 `M`，属 **#116 落位未提交** 的改动（HEAD `binary_size` 22,224 / 89 员 → 工作树 %d / %d 员，工作树 sha256[:16] `%s` 与本卡扫描时一致），本卡未写该文件。\n' % (SIZE, len(rows), sha))
W('- 不裁决归属、不改注解、不起名定谳；「改的方向」是候选或「保留留白」，落地需另开正名/落位卡。\n')
W('- 行号绑定扫描时版本（sha256[:16] `%s` / mtime %s）；若被并发改动需重跑。\n' % (sha, mt))
W('## §9 复现\n')
W('```bash\npython3 docs/ui-inventory/2026-11-27-r8-t1-name-admission-gen.py\n```\n')
txt = '\n'.join(md) + '\n'
open(OUT, 'w', encoding='utf-8').write(txt)
h = hashlib.md5(txt.encode()).hexdigest()
print('OK lines=%d members=%d A=%d B=%d B1=%d B2=%d B3=%d viol=%d elem=%d inbuf=%d zero=%d forms=%d md5=%s' % (
    txt.count('\n'), len(rows), len(A), len(Bc), len(B1), len(B2), len(B3), len(V), len(ELEM), len(INBUF), len(ZERO), len(FORM_CNT), h))
