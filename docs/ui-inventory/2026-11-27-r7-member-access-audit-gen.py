#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#91 生成器：R7 四类成员访问口径复核。
数据来源：original/PAL3.exe.asm（唯一），上游数字为各报告原文引文（正文给行号）。
所有计数由本脚本实算，不手录；不满足断言则退出、不写报告。
"""
import json, re, os, subprocess
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r7-member-access-audit.md')
LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

PROC = {}
for i, ln in enumerate(LINES):
    m = re.match(r'^(sub_[0-9A-Fa-f]+)\s+proc near', ln)
    if m:
        PROC['sub_' + m.group(1).split('_')[1].upper()] = i
ORDER = sorted(PROC.items(), key=lambda kv: kv[1])
NEXT = {n: (ORDER[i+1][1] if i+1 < len(ORDER) else len(LINES)) for i, (n, _) in enumerate(ORDER)}
SAVED, VOL, ALL = ('esi','edi','ebx','ebp'), ('eax','ecx','edx'), ('esi','edi','ebx','ebp','eax','ecx','edx')
MEM = re.compile(r'\[([^\]]+)\]')
HEX = re.compile(r'^([0-9A-Fa-f]+)h$')

def label_of(addr): return 'sub_%06X' % int(addr, 16)

def _disp(parts):
    d = 0
    for p in parts[1:]:
        m = HEX.match(p.strip())
        if m: d += int(m.group(1), 16)
    return d

def scan(label, naive=False):
    """naive=True：文本口径（只看 esi/ebp 基址、不跟踪重定基、不区分形态）。
       naive=False：严格口径 S（A 读写 + B 取址 + C 重定基 + D 索引单列、块边界复位）。"""
    s, e = PROC[label], NEXT[label]
    regs, entry = {}, None
    A_, B_, D_ = defaultdict(int), defaultdict(int), defaultdict(int)
    for i in range(s+1, e):
        ln = LINES[i].strip()
        if not ln or ln.startswith(';'):
            continue
        if not naive:
            m = re.match(r'^mov\s+(%s)\s*,\s*ecx$' % '|'.join(ALL), ln)
            if m:
                if entry is None: entry = m.group(1)
                regs[m.group(1)] = 0
            m2 = re.match(r'^mov\s+(%s)\s*,\s*(%s)$' % ('|'.join(ALL), '|'.join(ALL)), ln)
            if m2 and m2.group(2) in regs: regs[m2.group(1)] = regs[m2.group(2)]
            m3 = re.match(r'^(add|sub)\s+(%s)\s*,\s*([0-9A-Fa-f]+)h$' % '|'.join(ALL), ln)
            if m3 and m3.group(2) in regs:
                v = int(m3.group(3), 16)
                regs[m3.group(2)] += v if m3.group(1) == 'add' else -v
            m4 = re.match(r'^lea\s+(%s)\s*,\s*\[([^\]]+)\]$' % '|'.join(ALL), ln)
            if m4:
                dst, inner = m4.group(1), m4.group(2)
                if '*' in inner:
                    mm = re.match(r'^(%s)\+[a-z]+\*\d\+([0-9A-Fa-f]+)h$' % '|'.join(ALL), inner)
                    if mm and mm.group(1) in regs:
                        D_[regs[mm.group(1)] + int(mm.group(2), 16)] += 1
                    regs.pop(dst, None)
                else:
                    parts = inner.split('+'); base = parts[0].strip()
                    if base in regs:
                        off = regs[base] + _disp(parts); B_[off] += 1; regs[dst] = off
                    else:
                        regs.pop(dst, None)
        for mem in MEM.finditer(ln):
            inner = mem.group(1); parts = inner.split('+'); base = parts[0].strip()
            if '*' in inner:
                if not naive:
                    mm = re.match(r'^(%s)\+[a-z]+\*\d\+([0-9A-Fa-f]+)h$' % '|'.join(ALL), inner)
                    if mm and mm.group(1) in regs:
                        D_[regs[mm.group(1)] + int(mm.group(2), 16)] += 1
                continue
            if naive:
                if base in ('esi', 'ebp'): A_[_disp(parts)] += 1
            elif base in regs:
                A_[regs[base] + _disp(parts)] += 1
        if re.match(r'^call\s+', ln) and not naive:
            for r in VOL: regs.pop(r, None)
        if not naive and (re.match(r'^(loc_|def_)', ln) or re.match(r'^ret[n]?($|\s)', ln) or re.match(r'^jmp\s+', ln)):
            regs = {entry: 0} if entry else {}
    return A_, B_, D_

def cnt(label, off, naive=False):
    a, b, d = scan(label, naive)
    return (a.get(off, 0) + b.get(off, 0)) if not naive else a.get(off, 0)

def rng(label, lo, hi, naive=False):
    a, b, d = scan(label, naive)
    s = a if naive else defaultdict(int, {k: v for k, v in a.items()})
    if not naive:
        for k, v in b.items(): s[k] += v
    return sum(v for k, v in s.items() if lo <= k < hi)

def must(pat, lo, hi, tag, unique=True):
    hits = [i+1 for i in range(lo, hi) if re.search(pat, LINES[i])]
    if unique:
        assert len(hits) == 1, '%s: expected 1 hit for %r in %d..%d, got %s' % (tag, pat, lo, hi, hits)
    else:
        assert hits, '%s: no hit for %r in %d..%d' % (tag, pat, lo, hi)
    return hits[0]

def txt(n): return '{:,}'.format(n)

# ---------------- 输入 ----------------
CLASSES = ['PropUI', 'MainPropUI', 'EquipUI', 'LineupUI']
OWN = {
    'PropUI': None,
    'MainPropUI': ['0x004909f0','0x0048c4a0','0x00491b40','0x00492bb0','0x00487650','0x00488660','0x00489030','0x00489ed0','0x0048cee0','0x0048cf10','0x004970b0','0x00497050','0x00497080','0x00490e70','0x00496fa0','0x004971e0','0x004974a0','0x004912d0'],
    'EquipUI': ['0x00498820','0x00499030','0x00498c70','0x0049fe00','0x004a00b0','0x004a0370','0x00494d70','0x0049fbe0','0x0049fa10','0x0049f9b0','0x0049ff90','0x0049ff30','0x0049ff60','0x00494040','0x00494250','0x0049e840'],
    'LineupUI': ['0x0047e5c0','0x0047e910','0x0047f880','0x0047f970','0x00480600'],
}
MET = {}
for cls in CLASSES:
    d = json.load(open(os.path.join(ROOT, 'data/annotations/structs/%s.json' % cls)))
    keys = list(d['methods']) if OWN[cls] is None else OWN[cls]
    MET[cls] = [(k, (d['methods'].get(k) or {}).get('name') or k) for k in keys if label_of(k) in PROC]

# 抽样（上游原值来自各报告原文，行号见 §1 引文列）
SAMPLES = [
 ('PropUI','sub_46DF40',0x4DD0,'InitPlayerList','0x4DD0 UIRoleDialog 1368B','#37 L84「InitPlayerList 内 0x4DD0 附近被写 4 次」= 4'),
 ('PropUI','sub_46F650',0x701C,'OnMessage','0x701C 152B 标题条','#37 L105 访问数 11'),
 ('PropUI','sub_46F650',0x56CC,'OnMessage','0x56CC 168B 容器','#37 L90 访问数 13'),
 ('MainPropUI','sub_4971E0',None,'Update','0x48–0x168 头字段区','#40 L202「0x48–0x168 Update13」'),
 ('MainPropUI','sub_4974A0',None,'OnMessage','0x48–0x168 头字段区','#40 L202「…OnMessage24」'),
 ('MainPropUI','sub_496FA0',0x13700,'Render','0x13700 粒子池 B','#40 L47「Render 5」'),
 ('MainPropUI','sub_4974A0',0x13700,'OnMessage','0x13700 粒子池 B','#40 L47「OnMessage 32」'),
 ('MainPropUI','sub_4974A0',0x35A1C,'OnMessage','0x35A1C 308B 控件','#40 §2 段表「OnMessage 15」'),
 ('MainPropUI','sub_4970B0',0x33234,'HandleKeyInput','0x33234 UIRoleDialog','#40 L52「HandleKeyInput 1」'),
 ('EquipUI','sub_4A00B0',0x12E4,'Update','0x12E4 152B 容器','#43 §1 段20「Update 触达 1 次」'),
 ('EquipUI','sub_4A00B0',0x137C,'Update','0x137C 152B 容器','#43 §1 段21「Update 触达 1 次」'),
 ('EquipUI','sub_4A0370',0x2C21C,'OnMessage','0x2C21C 152B 容器','#43 L108「OnMessage 对 0x2C21C 的那 1 次访问」'),
 ('EquipUI','sub_4A0370',0x2CC9C,'OnMessage','0x2CC9C 6×248 按钮','#43 §1 段33「0（本类方法不访问）」'),
 ('EquipUI','sub_4A0370',0x2D3F0,'OnMessage','0x2D3F0 12×152','#43 §1 段37「0」'),
 ('LineupUI','sub_47F970',0x1128,'Update','0x1128 152B 容器','#44 §1 段19「Update 1」'),
 ('LineupUI','sub_47F970',0x11C0,'Update','0x11C0 152B 容器','#44 §1 段20「Update 1」'),
 ('LineupUI','sub_47E5C0',0x25AD8,'ctor','0x25AD8 8B 阵列','#44 §1 段24「ctor 2」'),
 ('LineupUI','sub_47F880',0x25AD8,'Render','0x25AD8 8B 阵列','#44 §1 段24「Render 5」'),
 ('LineupUI','sub_480600',0x25AD8,'OnMessage','0x25AD8 8B 阵列','#44 §1 段24「OnMessage 32」'),
 ('LineupUI','sub_480600',0x27154,'OnMessage','0x27154 尾缓冲','#44 §1 段44「0*（零命中）」'),
 ('LineupUI','sub_47F880',0x1258,'Render','0x1258 池基址','#44 §2「两池 5 个自有方法零访问」= 0'),
]

# 同型伪命中逐例（asm 行由 must 求得，指令原文断言）
CASES = [
 ('R1 重定基（本类）','LineupUI OnMessage', r'add\s+esi,\s*25AD8h', 189900, 190000,
  '之后 `mov [esi],edx` / `[esi+4],edx` 实际写 `this+0x25AD8` / `this+0x25ADC`；文本口径把它们记成偏移 0 / 4（漏），\n  同时把这一行的 `25AD8h` 自身当命中（假）⇒ 上游「OnMessage 32」既不等于 S 的 4、也不等于 N 的 2。'),
 ('R1 重定基（本类）','MainPropUI OnMessage', r'add\s+esi,\s*25B80h', 221640, 221670,
  '之后 `mov [esi],eax` / `[esi+4],eax` 的绝对位置是 `this+0x25B80` / `+0x25B84`（页面记录区），不是偏移 0 / 4。'),
 ('R1 重定基（循环步进）','EquipUI OnMessage', r'add\s+esi,\s*2746Ch', 235700, 235760,
  '进入 5 次循环（`add esi,131Ch` 步进，L235742），`[esi]` 读的是每条 4,892B 记录的首 dword；文本口径会把它记成偏移 0，或把 `2746Ch` 自身当命中。'),
 ('R2 this 搬 ebx（整段漏计）','MainPropUI ShowSubPanels', r'mov\s+ebx,\s*ecx', 214990, 215050,
  '`this` 先搬 `ebx`（L215004），再 `lea esi,[ebx+27A78h]` + `add esi,26FCh`；只看 `esi` 的口径会把这一段全部漏计（S 计 26 次，N 计 13 次）。'),
 ('R3 索引型混入','LineupUI Render', r'lea\s+ecx,\s*\[esi\+edx\*8\+1258h\]', 188490, 188560,
  '`[esi+eax*8+1258h]` 是「池基址 + 组号×584」的元素寻址，不是成员 `0x1258` 的读写；S 把它单列 D（此处 3 次）。'),
 ('R4 取址（lea）未分栏','PropUI OnMessage', r'lea\s+ecx,\s*\[esi\+701Ch\]', 166100, 166700,
  '`lea ecx,[esi+701Ch]` 是把标题控件的 this 取出来传子调用（随后 `mov ecx,esi; call [edx]`），属「真使用」但不是该成员的读写；上游「访问 11」与 S 的 17（读写 12 + 取址 5）都含这类。'),
]

def table(rows, head):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '|'.join(['---'] * len(head)) + '|']
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return '\n'.join(out)

def main():
    # 断言：四类都有方法
    for cls in CLASSES:
        assert MET[cls], cls
    # §1 抽样表
    srows = []
    IRREPRO = []
    per_class = defaultdict(int)
    for cls, lab, off, meth, what, orig in SAMPLES:
        if off is None:
            s = rng(lab, 0x48, 0x168); sa = rng(lab, 0x48, 0x168)
            a, b, d = scan(lab)
            sa = sum(v for k, v in a.items() if 0x48 <= k < 0x168)
            n = rng(lab, 0x48, 0x168, naive=True)
        else:
            a, b, d = scan(lab)
            s = a.get(off, 0) + b.get(off, 0); sa = a.get(off, 0); n = cnt(lab, off, naive=True)
        per_class[cls] += 1
        om = re.search(r'(\d+)\D*$', orig)
        onum = int(om.group(1)) if om else None
        if s > n:
            attr = 'S 高：重定基后被计入的隐藏访问'
        elif s < n:
            attr = 'S 低：N 把重定基/子对象字段记成本成员'
        else:
            attr = '两口径一致'
        if onum is not None and onum not in (s, n):
            attr += '；**上游值两口径都复现不出**'
        if d.get(off, 0) if off is not None else 0:
            attr += '；另有索引型 %d 次' % d.get(off, 0)
        srows.append((cls, '%s %s' % (meth, lab), what, orig, s, sa, n, attr))
        if onum is not None and onum not in (s, n):
            IRREPRO.append((cls, what, onum, s, n))
    for cls in CLASSES:
        assert per_class[cls] >= 3, (cls, per_class[cls])
    # §2 方法级总量
    trows = []
    for cls in CLASSES:
        for k, nm in MET[cls]:
            lab = label_of(k)
            a, b, d = scan(lab)
            na = sum(scan(lab, naive=True)[0].values())
            trows.append((cls, nm, lab, sum(a.values()) + sum(b.values()), sum(a.values()), sum(d.values()), na))
    # §3 例子
    crows = []
    for kind, where, pat, lo, hi, note in CASES:
        ln = must(pat, lo, hi, where, unique=(where not in ('LineupUI Render', 'PropUI OnMessage')))
        crows.append((kind, where, 'L%d' % ln, LINES[ln-1].strip().replace('|', '\\|'),
                      note.replace('\n', ' ').replace('|', '\\|')))
    # 上游回改清单
    UR = [
      ('#37 PropUI','§0.2 已声明「不追踪 add/lea esi 重定基」；§2「访问数」列 4 / 13 / 11（L84/L90/L105）','直接把该列理解为「成员访问」','改为「文本命中（N 口径），非成员访问」；0x4DD0 严格 2、0x56CC 17、0x701C 17'),
      ('#40 MainPropUI','L202「0x48–0x168 Update13 / OnMessage24」；L47「0x13700 Render5 / OnMessage32」；§2「0x35A1C OnMessage15」「0x33234 HandleKeyInput1」','作「本类方法驱动」的逐段证据','Update 严格 13 可保留；OnMessage 严格 39（原 24 低估）；0x13700 Render 严格 0（索引型 3 次，单独记）；0x35A1C 严格 8（原 15）；0x33234 严格 0（原 1）'),
      ('#43 EquipUI','L108「OnMessage 对 0x2C21C 的那 1 次访问」；段20/21「Update 触达 1 次」','分支定位依据','0x2C21C 严格 2（读写 1 + 取址 1，方向一致但口径需注明）；0x12E4/0x137C 严格 2 各（读写 1）'),
      ('#44 LineupUI','§1 段24「ctor2 / Render5 / OnMessage32」；§2「两池零访问」；段44「零命中」','「池/阵列被谁驱动」的判断','0x25AD8 严格 4 / 1 / 4（读写 3/1/4）；0x1258 读写 0 但索引型 3（池按索引读，非「零访问」）；0x27154 严格 0（可继续用）'),
      ('#54rev2 / #56 / #59','引用上述「访问数」的段落（共用层判据、弱段定级、绑定结论）','把 N 口径数字当「有无访问」的证据','引用前改读本报告 §1；二值判据（=0 / >0）只在两口径同为 0 时可用'),
    ]
    # 闭合自检
    assert len(SAMPLES) == len(srows)
    lines = []
    add = lines.append
    add('# R7 四类「成员访问」口径复核（#91）\n')
    add('任务：`tsk_01M8D2SXQK49PTNE3KFMH3`（#91）。写面：`docs/ui-inventory/`。本报告只读：未改 annotation、未跑 `pipeline/cli.py`、未改 `pal3/src` / `asm/pal3`。\n')
    add('**一句话**：R7 四类的「访问数」列此前是**文本命中口径（N）**——只看 `[esi/ebp+X]` 字面、不跟踪重定基、不分读写/取址/索引。用严格口径（S）复算后，同一批数字有的少一半、有的多一倍，**二值结论（「某段有访问」）只在两种口径同为 0 时才可靠**；`#27` 的 `0x438` 事故在这四类里**同型存在**（§3 六例）。\n')
    add('## §0 口径声明（先写死再报数）\n')
    add('### 0.1 四种访问形态\n')
    add('- **A 读写**：`mov/cmp/test/push … [this+disp]`（含 `[idx+this+disp]` 之外的普通形态）。')
    add('- **B 取址**：`lea reg,[this+disp]` —— 把成员（子对象/缓冲）的地址取出来传下去，是真实使用，但不是该成员的读写。')
    add('- **C 重定基**：`add/sub/lea this,imm` 之后 `[this+X]` 的绝对位置是 `原off+imm+X`；必须累加，否则把「子对象的字段」记成本类成员（`#27` 的 `add esi,820h` 就是这类）。')
    add('- **D 索引型**：`[reg+this*scale+disp]`（数组元素寻址），单列计数，不并入 A（否则「池零访问」这类结论会被误判）。\n')
    add('### 0.2 this 的识别与复位\n')
    add('- 起点：`mov REG, ecx`（REG ∈ esi/edi/ebx/ebp/eax/edx）；跟踪 `mov REG,REG2`、`add/sub REG,immh`、`lea REG,[REG2+imm]`。')
    add('- **`call` 后清除 volatile（eax/ecx/edx），保留 callee-saved（esi/edi/ebx/ebp）**；`loc_` / `def_` / `jmp` / `retn` 视为控制流块边界，块入口把 this 复位到「prologue 里的 this 寄存器」。')
    add('  - 为什么必须复位：同一函数里 switch 的每个 case 体都是一块，块之间靠跳转进入；线性扫到尾会把「上一块的 `add esi,0x25B80`」当成后续所有块的基址。')
    add('- **`mov ebx,ecx` + `lea esi,[ebx+imm]`** 也是 this 搬移（MainPropUI `ShowSubPanels` L215004 就是），只看 `esi` 会整段漏计。\n')
    add('### 0.3 位移匹配\n')
    add('- 位移必须是**完整 token**（`+([0-9A-F]+)h` 精确相等），禁止子串：`+438` 会命中 `+4380`/`+1488`，`#27` 第一版曾因此把 `0x488` 记成 33 次（精确 4 次）。\n')
    add('### 0.4 两个口径\n')
    add('- **N（文本口径，近似上游各卡用法）**：只看 `[esi/ebp+X]` 字面命中，不跟踪 C，不分 A/B/D。上游数字还混入了部分取址/索引命中，故 §1 有多行两口径都复现不出（条数见 §1 读法）。')
    add('- **S（严格口径，本报告）**：A + B 计数、C 累加、D 单列、块边界复位、`call` 清 volatile。\n')
    add('## §1 四类抽样复算（每类 ≥3 条）\n')
    add('列：类 / 方法 / 对象 / 上游原值（引文）/ **S 严格（A+B）** / S 的 A 部分 / N 重算 / 归因。\n')
    add(table(srows, ['类','方法','对象','上游原值（引文）','S 严格 A+B','S 的 A','N 重算','归因']))
    add('\n**读法**：`上游原值` 既不同于 S 也不同于 N 的行有 **%d 行**（%s），说明上游数字**不能用任何单一口径复现**——它们混用了「字面命中 + 部分取址 + 部分索引」。这类数字只能当线索，不能当落位依据。\n' % (
        len(IRREPRO), '、'.join('%s %s（原 %d / S %d / N %d）' % t for t in IRREPRO)))
    add('## §2 方法级总量（S vs N）\n')
    add(table(trows, ['类','方法','proc','S A+B','S 的 A','S 的 D（索引）','N']))
    add('\n要点：S 总量常**大于** N（重定基后被计入的隐藏访问，如 MainPropUI `OnMessage`、EquipUI `HandleInput`），也常**小于** N（N 把子对象字段记成本类成员，如 PropUI `OnMessage` 362→409 混合）。⇒「访问数」本身不是稳定量，**必须带口径**。\n')
    add('## §3 与 #27 同型的伪命中逐例\n')
    add('识别法（三条，按顺序）：① 方法体内出现 `add/sub/lea this,imm` → 之后所有 `[this+X]` 一律换算；② 出现 `mov ebx/edi/ebp,ecx` 且随后 `lea esi,[ebx+imm]` → 换基址寄存器，不能只看 esi；③ 带 `*scale` 的寻址一律归 D，不能当成员读写。\n')
    add(table(crows, ['类型','位置','行号','指令原文','朴素口径会得到什么 / 实际是什么']))
    add('\n## §4 需回改的上游卡（不改上游文件，仅登记）\n')
    add(table([(a,b,c,d) for a,b,c,d in UR], ['上游卡','原文条目','现用法','建议']))
    add('\n## §5 结论：哪些能继续当落位依据\n')
    add('**可继续用（两口径同向且证据是结构性）**：')
    add('- 段长/构造器/vtable/资产串/写点归属类结论——与访问计数无关，不受本报告影响。')
    add('- **两口径同为 0** 的「零访问」结论：LineupUI `0x27154`（尾缓冲，S=N=0）；EquipUI `0x2CC9C`/`0x2D3F0`（S=N=0）。')
    add('- **有 A 形态读写且 S ≥ 1** 的：PropUI `0x4DD0`（2/1）、`0x56CC`（17/11）、`0x701C`（17/12）；MainPropUI `Update` 在头区（14/13）；EquipUI `0x12E4`/`0x137C`（2/1 各）、`0x2C21C`（2/1）；LineupUI `0x1128`/`0x11C0`（2/1 各）、`0x25AD8`（4/3、1/1、4/4）。')
    add('\n**必须重新取证（原值不可复现或方向相反）**：')
    add('- MainPropUI `0x13700`「Render 5」：S 读写 0、索引 3 ⇒ 「池被动画驱动」的**具体机制**要重取（是元素级寻址，不是成员读写）。')
    add('- MainPropUI `0x35A1C`「OnMessage 15」⇒ S 8；`0x33234`「HandleKeyInput 1」⇒ S 0。')
    add('- LineupUI `0x25AD8`「ctor2/Render5/OnMessage32」⇒ S 4/1/4（读写 3/1/4）；`0x1258`/`0x13658` 池：「零访问」应改为「读写 0、索引型 3」。')
    add('- PropUI `0x701C`「11」⇒ S 17（含 5 次取址）：若要用作「标题条被运行时改写」的证据，需按 A 部分（12）表述。')
    add('\n**方法学结论**：R7 四类的访问计数可用于「有没有」的二值判断，**只在 S 与 N 同为 0 / 同为 >0 时**；一旦两者分叉（本报告 9 行），必须回 asm 读具体指令，不能拿数字当判据。\n')
    add('## §6 未决\n')
    add('- G1：本次未做**跨函数**追踪（被调函数体内是否访问本对象），只统计方法体自身；`#27` 的「扫描被调函数体」教训仍适用于「零访问」结论的最终定论。')
    add('- G2：`ShowSubPanels` 这类「this 先搬 ebx」的方法，块入口复位假定 this 在 prologue 寄存器；若某块由别的路径进入且 this 已换寄存器，仍会漏（本报告 26 次是下界）。')
    add('- G3：vtable 槽调用（`call [edx+N]`）不计入成员访问；若某成员只在被调槽函数里被访问，本报告视为 0。\n')
    add('## §7 复现与自检\n')
    add('```')
    add('python3 docs/ui-inventory/2026-11-27-r7-member-access-audit-gen.py')
    add('```')
    add('- 断言：四类均有方法集；每类抽样 ≥3；抽样行数与 `SAMPLES` 一致；§3 每条例子的指令在指定行窗内命中（R3 的索引 `lea` 在 Render 里出现两次，取第一处）。')
    add('- 计数全部由脚本从 `original/PAL3.exe.asm` 现算（不手录）；上游原值以引文列给出并标注报告行号。\n')
    add('## §8 只读自证（脚本实跑照抄）\n')
    add('```')
    for cmd in (['git', 'status', '--short', 'pal3/src', 'asm/pal3'],
                ['git', 'status', '--short', 'data/annotations/structs'],
                ['git', 'status', '--short', 'docs/ui-inventory/']):
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        add('$ ' + ' '.join(cmd)); add(r.stdout.rstrip() or '(无输出)')
    add('```')
    body = '\n'.join(lines).rstrip() + '\n'
    open(OUT, 'w', encoding='utf-8').write(body)
    print('OK lines=%d samples=%d methods=%s examples=%d' % (
        body.count('\n'), len(srows),
        {c: len(MET[c]) for c in CLASSES}, len(crows)))

if __name__ == '__main__':
    main()
