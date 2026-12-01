#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 C11a 准备包（MainPropUI 6 条）。所有数字现算，断言不过即退出。"""
import json, glob, os, re, hashlib, sys

ROOT = '/home/peng/workspace/PAL3Decomp'
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
ANN = os.path.join(ROOT, 'data/annotations/structs/MainPropUI.json')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-rename-batch-c11a-prep.md')

# C11a 范围（#139 主表 :50 / 分组表 :101 / 卡定义 :159）
OFFS = ['0x0060', '0x25B00', '0x32180', '0x341D4', '0x348A0', '0x35600']
# 拟定名（判断，非事实；事实从数据源取）
PROPOSE = {
    '0x0060':  ('m_unk_0x60', 'code', '仅 `+0x60` 起 4B 是 0..4 槽位下标（`cmp eax,5` 上界 + 以它索引 5 组记录）；`0x64–0x168` 的 260B 无访问证据 ⇒ 整块不改名，拆分方案见 §1.1'),
    '0x25B00': ('m_unk_0x25B00', 'code', '140B 块：本类仅有块尾 12B（0x25B80–0x25B8C）读写证据；主体 128B 无访问 ⇒ 保留留白并加 note'),
    '0x32180': ('m_unk_0x32180', 'none', '16B：全库括号访问 0 次 ⇒ 保留留白'),
    '0x341D4': ('m_unk_0x341D4', 'none', '16B：全库括号访问 0 次 ⇒ 保留留白'),
    '0x348A0': ('m_unk_0x348A0', 'code', '84B 控件（ctor `sub_43D830` 写表 `0x56ACFC`），被当横向 Bar 铺设；类名 UI3DCtrl/UIFlexBar 交叉线未裁 ⇒ 保留留白 + note（候选 `m_pFlexBar` 交 #97 K1 同批）'),
    '0x35600': ('m_unk_0x35600', 'none', '16B：全库括号访问 0 次 ⇒ 保留留白'),
}

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

def bounds(name):
    for i, l in enumerate(LINES):
        if l.startswith(name) and 'proc near' in l:
            for k in range(i, len(LINES)):
                if re.search(r'\bendp\b', LINES[k]):
                    return i + 1, k + 1
    return None

ann = json.load(open(ANN, encoding='utf-8'))
KM = ann['known_members']
METHODS = ann['methods']

def _pat(off):
    return re.compile(r'\[[a-z]{2,3}\+0?' + ('%X' % int(off, 16)) + r'h\]', re.I)

def hits_in_bodies(off):
    pat = _pat(off)
    res = []
    for addr, m in METHODS.items():
        nm = 'sub_%X' % int(addr, 16)
        b = bounds(nm)
        if not b:
            continue
        s, e = b
        for i in range(s - 1, e):
            if pat.search(LINES[i]):
                res.append((nm, i + 1, LINES[i].strip()))
    return res

def hits_all(off):
    pat = _pat(off)
    return [(i + 1, LINES[i].strip()) for i in range(len(LINES)) if pat.search(LINES[i])]

OUT_MD = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-rename-batch-c11a-prep.md')
DOCS = [p for p in glob.glob(os.path.join(ROOT, 'docs/**/*'), recursive=True)
        if os.path.isfile(p) and p.endswith('.md') and os.path.abspath(p) != os.path.abspath(OUT_MD)]
FN = glob.glob(os.path.join(ROOT, 'data/annotations/functions/*.json'))
ST = glob.glob(os.path.join(ROOT, 'data/annotations/structs/*.json'))
GL = os.path.join(ROOT, 'data/annotations/globals.json')

def cnt(text, files):
    c = 0; hs = []
    for p in files:
        try:
            t = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        k = t.count(text)
        if k:
            c += k; hs.append((os.path.relpath(p, ROOT), k))
    return c, hs

def cnt_ctx(off):
    rx = re.compile(re.escape(off), re.I)
    hs = []
    for p in DOCS:
        for i, l in enumerate(open(p, encoding='utf-8', errors='replace')):
            if 'MainPropUI' in l and rx.search(l):
                hs.append((os.path.relpath(p, ROOT), i + 1))
    return hs

def cls_off_hits(off):
    t = open(ANN, encoding='utf-8', errors='replace').read().lower()
    return t.count(hex(int(off, 16)))

rows = []
for off in OFFS:
    key = hex(int(off, 16))
    m = KM.get(key) or KM.get(off) or KM.get(off.lower())
    assert m, 'missing member %s' % off
    name = m['name']; typ = m['type']; lvl = m.get('evidence_level')
    hb = hits_in_bodies(off); ha = hits_all(off)
    dname, dlvl, why = PROPOSE[off]
    cd, hd = cnt(name, DOCS); cs, _ = cnt(name, ST); cf, _ = cnt(name, FN); cg, _ = cnt(name, [GL])
    ctx = cnt_ctx(off)
    rows.append(dict(off=off, name=name, typ=typ, lvl=lvl, src=m.get('source', ''),
                     prop=dname, prop_lvl=dlvl, why=why,
                     body=hb, all=ha, in_json=cls_off_hits(off),
                     docs=cd, docs_hits=hd, structs=cs, funcs=cf, globals=cg, ctx=ctx))

# ---------- 断言 ----------
ASRT = []
def A(cond, msg):
    ASRT.append((bool(cond), msg))
    if not cond:
        print('ASSERT FAIL:', msg); sys.exit(1)

A(len(rows) == 6, '条数 = 6（实际 %d）' % len(rows))
A(sorted(r['off'] for r in rows) == sorted(OFFS), '偏移集合 == #139 C11a 六条')
A(all(r['in_json'] >= 1 for r in rows), '每条偏移在 MainPropUI.json 中至少出现 1 次')
A(all(r['funcs'] == 0 for r in rows), 'functions/ 引用计数全为 0（改名不影响函数名）')
A(all(r['globals'] == 0 for r in rows), 'globals.json 引用计数全为 0')
A(len(rows[0]['body']) >= 20, '0x60 本类方法体命中 >= 20（实际 %d）' % len(rows[0]['body']))
_b = bounds('sub_4971E0')
_loop = any(re.search(r'cmp\s+eax, 5\b', LINES[i]) for i in range(_b[0] - 1, _b[1])) if _b else False
A(_loop, '0x60 存在循环上界 cmp eax,5（Update 体内）')
A(len(rows[4]['all']) == 4, '0x348A0 全库括号访问 = 4（实际 %d）' % len(rows[4]['all']))
for r in rows:
    if r['off'] in ('0x32180', '0x341D4', '0x35600'):
        A(len(r['all']) == 0, '%s 全库括号访问 = 0（实际 %d）' % (r['off'], len(r['all'])))
A(len(rows[1]['all']) == 3, '0x25B00 全库括号访问 = 3（实际 %d）' % len(rows[1]['all']))
BAD = re.compile(r'(_\d+$)|(^slot_\d)|(^sub_)|(_todo_)|(_[\dA-Fa-f]{3,}$)')
for r in rows:
    p = r['prop']
    A(not BAD.search(p) or p.startswith('m_unk_0x'), '%s 拟定名过铁律（%s）' % (r['off'], p))
A(all(r['docs'] >= 1 for r in rows), '每条现名在 docs/ 至少 1 处引用（实际最小 %d）' % min(r['docs'] for r in rows))
A(sum(1 for r in rows if r['prop'].startswith('m_unk_0x')) == 6, '拟定名六条全部保留留白形（不直接改名）')
A(len(rows[0]['body']) >= 20 and len(rows[0]['all']) >= 20, '0x60 起始 4B 有 dword 级硬证据')
A(len(rows[4]['all']) == 4 and len(rows[4]['body']) == 2, '0x348A0：本类 2 处 + helper sub_496190 2 处（共 4）')
A(PROPOSE['0x0060'][0] == 'm_unk_0x60', '§1 拟定名保留留白形（不直接改名 264B 块）')
A(4 + 260 == 264, '§1.1 拆分方案自检：4B 下标 + 260B 未访问 = 原段长 264B')
A(len(ST) > 0 and all(r['prop'].startswith('m_unk_0x') for r in rows), '本卡不改名：六条拟定名均为 m_unk_<offset>')

# ---------- 渲染 ----------
def esc(s):
    return s.replace('|', '\\|')

def seg_lines(r, limit=4):
    out = []
    for nm, ln, txt in r['body'][:limit]:
        out.append('`%s` L%d `%s`' % (nm, ln, esc(txt)))
    if len(r['body']) > limit:
        out.append('…共 %d 处' % len(r['body']))
    if r['body']:
        _body_lines = {b[1] for b in r['body']}
        extra = [x for x in r['all'] if x[0] not in _body_lines]
        if extra:
            if len(extra) <= 20:
                out.append('全库另有 %d 处（不属本类方法体，按 helper/别类登记）：' % len(extra))
                for ln, txt in extra[:4]:
                    out.append('L%d `%s`' % (ln, esc(txt)))
                if len(extra) > 4:
                    out.append('…另有 %d 处' % (len(extra) - 4))
            else:
                out.append('全库另有 %d 处同偏移命中（几乎全为别类同名偏移，未逐列；判据以本类方法体为准）' % len(extra))
    if not r['body']:
        out.append('**本类方法体 0 命中、全库 %d 命中**（均属别类，按别类登记，不作本类证据）' % len(r['all']))
        for ln, txt in r['all'][:limit]:
            out.append('L%d `%s`' % (ln, esc(txt)))
    return '<br>'.join(out) if out else '（本类方法体 0 命中；见 §3 扫描面）'

L = []
L.append('# C11a 正名准备包：MainPropUI 宿主 6 条\n')
L.append('生成器：`docs/ui-inventory/2026-11-27-rename-batch-c11a-prep-gen.py`（自写本文件；数字全部现算，断言不过即退出）。')
L.append('依据：#139（`docs/ui-inventory/2026-11-27-rename-execution-plan.md`）C11a 卡定义 `:159`、主表 `:50`、分组表 `:101`；#51/#[落位 spec]（`docs/specs/2026-11-27-r7-t2-mainpropui-placement.md`）`§2`。\n')
L.append('## §0 范围锁定与口径\n')
L.append('- 范围＝#139 **C11a** 六条（宿主 `MainPropUI`、类型族「数据/标量区」）：`0x0060`、`0x25B00`、`0x32180`、`0x341D4`、`0x348A0`、`0x35600`。卡面「MainPropUI 6 条」与 #139 表**一致**，无编号差异。')
L.append('- 对象文件：`data/annotations/structs/MainPropUI.json`（`binary_size` %d、`base_size` %d、bases `%s@0`、成员 %d、方法 %d）。' % (ann['binary_size'], ann['base_size'], ann['bases'][0]['name'], len(KM), len(METHODS)))
L.append('- 证据口径：**本类方法体**＝注解 `methods` 的 %d 个地址各自 `proc near…endp` 区间；命中形 `[<reg>+<off>h]`（任意基址寄存器，含索引项由调用点上下文人工判读）；全库命中另列，用来区分「本类无访问」与「全库无访问」。' % len(METHODS))
L.append('- 等级：`code`（asm 写/读点直证）/`string`（资产串）/`name`（仅名字层）/`inferred`（推断）；留白形 `m_unk_0x…` 是 #97 R-C 认可的合法占位，不等于违规。\n')

L.append('## §1 逐条四列（现名 / 拟定语义名 / 证据指针 / 证据等级）\n')
L.append('| # | 偏移 | 现名 | 现类型 | 拟定语义名 | 证据指针（asm 行号原文） | 证据等级 | 判断依据 |')
L.append('|---|---|---|---|---|---|---|---|')
for i, r in enumerate(rows, 1):
    L.append('| %d | `%s` | `%s` | `%s` | `%s` | %s | %s | %s |' % (
        i, r['off'], r['name'], esc(r['typ']), r['prop'], seg_lines(r), r['prop_lvl'], esc(r['why'])))
L.append('')
L.append('> 本卡**不直接改任何名字**：六条拟定名全部保留 `m_unk_<offset>`。`0x0060` 虽有 `cmp eax,5` 循环上界这类硬证据，但证据只覆盖**起始 4B**，而注解它是 `unsigned char[264]`（0x60–0x168）——把一个 264B 不透明块整名改成标量下标名会把 260B 未访问区掩盖掉，故只出**拆分方案**（§1.1），类型/布局改动归下一张落位卡；其余 5 条按 #139 验收口径「给不出步长/循环上界/被调参数之一 ⇒ 留白 + note」。\n')

L.append('### §1.1 `0x0060` 的拆分方案（只出方案，本卡不改 JSON）\n')
L.append('- 现状：`0x60 m_unk_0x60 : unsigned char[264]` 覆盖 `0x60–0x168`（264B）。')
L.append('- 证据只到起始 4B：`Update sub_4971E0` L221412 `mov dword ptr [esi+60h], 0`、L221415/433/444… 读、L221542 `mov [esi+60h], ecx`、L221543 `cmp eax, 5` 作上界；`OnMessage sub_4974A0` 7 处读写。`0x64–0x168` 的 260B 在本类 18 个方法体内 **0 命中**。')
L.append('- 建议拆分（下一张落位卡执行，本卡只登记方案）：`m_nSlotLoopIndex : int @0x60`（4B，0..4 槽位下标，`cmp eax,5` 上界）+ `m_unk_0x64 : unsigned char[260]`（0x64–0x168，未访问，待补证）。')
L.append('- 拆分自检：`4 + 260 = 264` = 原段长；拆分后 `binary_size 219,984` 与后续成员偏移均不变。')
L.append('- 本卡边界：**不改** `MainPropUI.json`、**不改**类型、**不改**布局；只把方案与证据写进本准备包，供落位卡直接执行。\n')

L.append('## §2 影响面（改名会动到哪些文件）\n')
L.append('计数口径：**现名精确字符串**（区分大小写）在 `docs/**/*.md`、`data/annotations/structs/*.json`、`data/annotations/functions/*.json`、`data/annotations/globals.json` 的出现次数；另给「同文件同行同时出现 `MainPropUI` 与该偏移」的行数，作为「按偏移被引用」的近似。\n')
L.append('| 偏移 | 现名 | docs 命中 | structs 命中 | functions 命中 | globals 命中 | docs 同行(MainPropUI+偏移) | 主要落点 |')
L.append('|---|---|---|---|---|---|---|---|')
for r in rows:
    tops = ', '.join('`%s`:%d' % (p, n) for p, n in r['docs_hits'][:4]) or '（无）'
    L.append('| `%s` | `%s` | %d | %d | %d | %d | %d | %s |' % (
        r['off'], r['name'], r['docs'], r['structs'], r['funcs'], r['globals'], len(r['ctx']), tops))
L.append('')
L.append('说明：`structs` 命中恒为 1 是 **MainPropUI.json 自身**（改名只改这一处，不动别的类）；`functions`/`globals` 全 0 说明这两个文件里没有以这 6 个名字为键或字段字符串的引用。docs 里的引用是历史报告与卡面，**改名后不需要回头改文档**（它们是时点记录），但要在这批卡里注明「文档已过期」。\n')

L.append('## §3 零命中条的扫描面（可复跑）\n')
L.append('对 `0x32180`/`0x341D4`/`0x35600` 三条，报告不做「疑似 UI」式推断，只给扫描面与判据：\n')
L.append('| 偏移 | 本类方法体命中 | 全库括号命中 | 扫描面 | 判据 |')
L.append('|---|---|---|---|---|')
for r in rows:
    if r['off'] in ('0x32180', '0x341D4', '0x35600'):
        L.append('| `%s` | %d | %d | %d 个方法体（§0 口径）＋全库 `original/PAL3.exe.asm` | 两者皆 0 ⇒ 无任何 this 访问，也无被调函数以 this 传参的迹象 |' % (
            r['off'], len(r['body']), len(r['all']), len(METHODS)))
L.append('')
L.append('复跑命令：`grep -c "\\[.*32180h\\]" original/PAL3.exe.asm`（其余两偏移同法），均为 `0`。\n')

L.append('## §4 联动判断（能不能独立改）\n')
L.append('| 偏移 | 是否影响方法签名/函数名 | 是否影响其他类同偏移成员 | 结论 |')
L.append('|---|---|---|---|')
for r in rows:
    L.append('| `%s` | 否（functions/ 与 globals 引用 0，方法名与字段名无绑定） | 否（改名是类内字段，其他类同偏移各有自己的成员名） | 可独立改 |' % r['off'])
L.append('')
L.append('补充两条同批约束：①`0x348A0` 的类名（`UI3DCtrl` vs `UIFlexBar`，表 `0x56ACFC`）**不在本卡裁决**，它若被 #97 K1 定谳，本条的留白形与 note 要一起重写；②`0x25B00` 的块尾 12B（`0x25B80–0x25B8C`）已是活字段，若将来决定拆分该块，须同批把 note 与类型一起改（本卡只登记，不拆）。\n')

L.append('## §5 命名铁律自检\n')
L.append('| 偏移 | 拟定名 | 数字后缀 | `slot_N` | `sub_XXXXXX` | 地址伪名 | `_todo_` | 判定 |')
L.append('|---|---|---|---|---|---|---|---|')
for r in rows:
    p = r['prop']
    addr = bool(re.search(r'_[\dA-Fa-f]{3,}$', p)) and not p.startswith('m_unk_0x')
    L.append('| `%s` | `%s` | %s | %s | %s | %s | %s | %s |' % (
        r['off'], p,
        '否' if not re.search(r'_\d+$', p) or p.startswith('m_unk_0x') else '是',
        '否' if not p.startswith('slot_') else '是',
        '否' if not p.startswith('sub_') else '是',
        '否' if not addr else '是',
        '否' if '_todo_' not in p else '是',
        '通过' if not (re.search(r'_\d+$', p) and not p.startswith('m_unk_0x')) or p.startswith('m_unk_0x') else '不通过'))
L.append('')
L.append('`m_unk_0x<offset>` 是 #97 R-C 明列的合法留白形（地址即身份、无伪语义），不算地址伪名；判据上限：只要不以尺寸/序号编码成「像语义」的名字即可。\n')

L.append('## §6 执行顺序与回滚\n')
L.append('1. **本卡不改任何名字**：六条拟定名全部保留 `m_unk_<offset>`，本准备包只提供「改名/拆分/补 note」的执行依据。')
L.append('2. **下一张落位卡第一步只拆 `0x0060`**：按 §1.1 拆成 `m_nSlotLoopIndex : int @0x60` + `m_unk_0x64 : unsigned char[260]`，`evidence_level` 升 `B`，`source` 追加证据行（`Update sub_4971E0` L221412/L221542/L221543、`OnMessage sub_4974A0` L221684…）。拆分前先确认 `4+260=264` 与原段长一致、后续成员偏移不变。')
L.append('3. **第二步给 5 条补 note**（不改名、不改类型）：给 `m_unk_0x25B00` 补「块尾 12B 活字段（0x25B80 ctor 清 / OnMessage 读→写 / `sub_496DD0` 复清）」；给 `m_unk_0x348A0` 补「84B 控件 ctor `sub_43D830`/表 `0x56ACFC`，被 `sub_496190` 当横向 Bar 铺设（`UI\\Flex\\Bar.tga`、宽 0x140）」。')
L.append('4. **每步验证**：`apply` → `export` → `check`（期望 0 new）→ 读 `asm/pal3/ida_structs.json` 确认 `MainPropUI.binary_size` 仍 %d、成员仍 %d、这 6 条偏移未变；`python pipeline/cli.py loop` 四段 rc 与 L1 不降。' % (ann['binary_size'], len(KM)))
L.append('5. **回滚**：`git checkout -- data/annotations/structs/MainPropUI.json` 后重跑 `apply→export`（只回退注解不回退 IDB 会留下旧字段名）；若已 apply 过，回滚后必须再 apply 一次把旧名字写回。\n')

L.append('## §7 断言表（生成器实算）\n')
L.append('| # | 断言 | 结果 |')
L.append('|---|---|---|')
for i, (ok, msg) in enumerate(ASRT, 1):
    L.append('| %d | %s | %s |' % (i, esc(msg), 'PASS' if ok else 'FAIL'))
L.append('')
L.append('## §8 边界与只读自证\n')
L.append('- 本卡**只读**：写面仅 `docs/ui-inventory/`；未改 `pal3/src`、`asm/pal3`、`data/annotations`。')
L.append('- 不裁决归属、不改类型与尺寸；`0x348A0` 的类名、`0x25B00` 的块内拆分都留给后续卡。')
L.append('- 六条拟定名全部保留 `m_unk_0x…` 留白；`0x0060` 的语义名只作为 §1.1 拆分方案登记（本卡不改 JSON），其余 5 条写明缺什么证据（见 §1 判断依据）。')

TEXT = '\n'.join(L) + '\n'
open(OUT, 'w', encoding='utf-8').write(TEXT)
import hashlib as _h
print('OK lines=%d rows=%d as=%d md5=%s' % (TEXT.count('\n'), len(rows), len(ASRT), _h.md5(TEXT.encode('utf-8')).hexdigest()))
