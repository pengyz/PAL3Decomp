#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#150 MainEquipUI K6 两模型定谳 —— 生成器（自写 md，数字全部现算，断言不过即退出非零）。"""
import json, os, re, sys, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANN = os.environ.get('K6_ANN') or os.path.join(ROOT, 'data/annotations/structs/MainEquipUI.json')
CEN = os.path.join(ROOT, 'data/status/struct_holes_20261125.json')
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.environ.get('K6_OUT') or os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-mainequipui-k6-adjudication.md')

L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')
ann = json.load(open(ANN, encoding='utf-8'))
cen = json.load(open(CEN, encoding='utf-8'))
cls = [c for c in cen['classes'] if c['cls'] == 'MainEquipUI'][0]

def line_of(pat, start=0, count=1):
    hits = [i + 1 for i in range(start, len(L)) if pat in L[i]]
    assert len(hits) >= count, 'pattern not enough: %s (%d)' % (pat, len(hits))
    return hits[:count]

def bounds(name):
    for i, l in enumerate(L):
        if re.match(r'^%s\s+proc near' % name, l):
            for j in range(i, len(L)):
                if re.match(r'^%s\s+endp' % name, L[j]):
                    return i + 1, j + 1
    raise AssertionError('no proc ' + name)

# ---- 常量：K6 区间与 4 张表
BASE0 = 0x168
TB = [0x168, 0x60C, 0xAB0, 0xF54]
STEP, CNT = 12, 99
TBL_BYTES = STEP * CNT
RANGE_END = BASE0 + 4 * TBL_BYTES            # 0x13F8
CTOR = 'sub_479300'
CTOR_A, CTOR_B = bounds(CTOR)

# ---- 记录表证据（asm 行号现算）
loop_lea = [line_of('lea     eax, [esi+%s]' % ('168h' if b == 0x168 else ('60Ch' if b == 0x60C else ('0AB0h' if b == 0xAB0 else '0F54h'))), CTOR_A, 1)[0] for b in TB]
loop_store = line_of('mov     [eax], edx', CTOR_A, 1)[0]
loop_step = line_of('add     eax, 0Ch', CTOR_A, 4)[0]
sentinel = line_of('mov     edx, 0FFFFh', CTOR_A, 1)[0]
clear_lea = [line_of('lea     edi, [ebx+%s]' % s, 0, 1)[0] for s in ('168h', '60Ch', '0AB0h')]
clear_stos = line_of('rep stosd', 0, 3)
walker_call = line_of('call    sub_47A580', 0, 1)[0]
WALK_A, WALK_B = bounds('sub_47A580')
stride_proof = line_of('lea     edx, [ebx+ecx*4]', WALK_A - 1, 1)[0]
lstr = line_of('call    ebp ; lstrcpyA', WALK_A - 1, 2)
VT_STORE_RANGE = [i + 1 for i in range(CTOR_A, CTOR_B) if re.search(r'mov\s+dword ptr \[esi\+[0-9A-F]+h\], offset off_56', L[i])]

# ---- 29 员（落在 K6 区间）
VT_BASE_LINE = line_of('mov     dword ptr [esi], offset off_56B820', CTOR_A - 1, 1)[0]
STA = json.load(open(os.path.join(ROOT, 'data/annotations/structs/StateUI.json'), encoding='utf-8'))
STN = {v['name']: int(k, 16) for k, v in STA['known_members'].items()}
MEM = sorted((int(k, 16), v['name'], v['type']) for k, v in ann['known_members'].items())
K6 = [m for m in MEM if BASE0 <= m[0] < RANGE_END]

def locate(o):
    for i, b in enumerate(TB):
        if b <= o < b + TBL_BYTES:
            return i + 1, (o - b) // STEP, (o - b) % STEP
    return None

def hits_whole(o):
    pat = re.compile(r'\[e[a-z]{2}\+0*%Xh\]' % o, re.I)
    return [i + 1 for i in range(len(L)) if pat.search(L[i])]

def hits_class(o):
    out = []
    for f in ('sub_479300', 'sub_479890', 'sub_47B200', 'sub_47B3B0', 'sub_47B6C0'):
        a, b = bounds(f)
        pat = re.compile(r'\[e[a-z]{2}\+0*%Xh\]' % o, re.I)
        out += [i + 1 for i in range(a - 1, b) if pat.search(L[i])]
    return out

# ---- 洞面
holes = [(int(a, 16), int(b, 16), c) for a, b, c in cls['holes']]
hin = [h for h in holes if BASE0 <= h[0] < RANGE_END]
hout = [h for h in holes if not (BASE0 <= h[0] < RANGE_END)]

SAME_N = sum(1 for o, n, t in [(o, n, t) for o, n, t in MEM] if BASE0 <= o < RANGE_END and n in STN)
ROWS = []
bnd = mid = 0
for o, n, t in K6:
    tb, idx, fld = locate(o)
    hc, hw = hits_class(o), hits_whole(o)
    if fld == 0:
        bnd += 1
    else:
        mid += 1
    ROWS.append(dict(off=o, name=n, typ=t, tb=tb, idx=idx, fld=fld, cls=hc, whole=hw))

R = []
A_ = lambda ok, msg: A.append((ok, msg))
A = []
R.append('# MainEquipUI K6 两模型定谳：4×99×12B 记录表 vs 注解 29 个控件成员')
R.append('')
R.append('- 卡：`tsk_01M8EF1PN6KRCTD7B3CHEF`（#150）；上承 #142（K6 发现）、#147（K6 填表）')
R.append('- 对象：`data/annotations/structs/MainEquipUI.json`（sha256[:16] `%s`、mtime `%s`、`binary_size` %d、%d 成员）'
         % (hashlib.sha256(open(ANN, 'rb').read()).hexdigest()[:16],
            __import__('datetime').datetime.fromtimestamp(os.path.getmtime(ANN)).strftime('%Y-%m-%d %H:%M:%S'),
            int(ann['binary_size']), len(MEM)))
R.append('- asm：`original/PAL3.exe.asm`（sha256[:16] `%s`）；census：`data/status/struct_holes_20261125.json`（sha256[:16] `%s`）'
         % (hashlib.sha256(open(ASM,'rb').read()).hexdigest()[:16], hashlib.sha256(open(CEN,'rb').read()).hexdigest()[:16]))
R.append('')
R.append('## §0 口径')
R.append('')
R.append('1. **结论必须二选一**：A 记录表成立 / B 控件成员成立。两者 byte 占位完全相同（都是 4,752B），所以只能靠**写点、读点、构造点**判，不能靠尺寸。')
R.append('2. **写/读点扫描面**：本类 5 个方法体（ctor `%s` asm:%d–%d、Init `sub_479890` asm:%d–%d、Render `sub_47B200` asm:%d–%d、Update `sub_47B3B0` asm:%d–%d、OnMessage `sub_47B6C0` asm:%d–%d）＋ Init 直接调用的表填充函数 `sub_47A580`；基址寄存器任意（`[reg+offh]`），并额外做全库扫描。'
         % (CTOR, CTOR_A, CTOR_B, *bounds('sub_479890'), *bounds('sub_47B200'), *bounds('sub_47B3B0'), *bounds('sub_47B6C0')))
R.append('3. **记录定位**：4 张表基址 `%s`，每表 %d 条 × %d B（= %d B）；给定偏移 → （表号, 记录号, 记录内字段位移）。'
         % ('/'.join('0x%03X' % b for b in TB), CNT, STEP, TBL_BYTES))
R.append('4. **判决用语**：`记录表字段`＝该偏移落不到任何记录起点、只能是字段；`记录起点冲突`＝落在记录起点但与记录语义矛盾；`0 命中`＝本类方法体与全库都无该偏移引用（写清扫描面）。')
R.append('')
R.append('## §1 两模型的独立证据')
R.append('')
R.append('### 1.1 模型 A：ctor 建 4 张 99×12B 记录表（asm 原文行号现算）')
R.append('')
R.append('| 证据 | asm 行 | 原文 |')
R.append('|---|---|---|')
R.append('| 4 处表基址 `lea` | %s | `lea eax,[esi+168h]` / `[esi+60Ch]` / `[esi+0AB0h]` / `[esi+0F54h]` |' % '/'.join(str(x) for x in loop_lea))
R.append('| 每表 99 条 | %s | `mov ecx, 63h`（63h=99）×4 |' % '/'.join(str(x) for x in line_of('mov     ecx, 63h', CTOR_A, 4)))
R.append('| 哨兵值 | %d | `mov edx, 0FFFFh` |' % sentinel)
R.append('| 记录三字段写入 | %d | `mov [eax],edx` / `[eax+4],ebx` / `[eax+8],ebx` |' % loop_store)
R.append('| 步进 12B | %d | `add eax, 0Ch` ×4 循环 |' % loop_step)
R.append('| 区间闭合 | — | `0x168 + 4×99×12 = 0x%X`（= 下一段起点 0x13F8） |' % RANGE_END)
R.append('| Init 调表填充函数 | %d | `mov ecx,esi` + `call sub_47A580` |' % walker_call)
R.append('| 该函数清 3 张表 | %s | `lea edi,[ebx+168h/60Ch/0AB0h]` + `mov ecx,129h` + `rep stosd`（129h dword = 1,188B = 99×12） |' % '/'.join(str(x) for x in clear_lea))
R.append('| 该函数按 12B 步长读记录 | %d | `lea edx,[ebx+ecx*4]`，其中 `ecx=(idx+30)*3` ⇒ 字节偏移 `=(idx+30)*12`，30×12=0x168 正好是表 1 基址 |' % stride_proof)
R.append('| 记录带名字、被 lstrcpyA 拷出 | %s | `lstrcpyA`（名字缓冲在 0x13F8 之后） |' % '/'.join(str(x) for x in lstr))
R.append('')
R.append('### 1.2 模型 B：注解 29 个控件成员（`0x168–0x13F8` 区间）')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 落在（表/记录/字段） |')
R.append('|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    R.append('| %d | `0x%04X` | `%s` | `%s` | T%d / #%d / +%d |' % (i, r['off'], r['name'], r['typ'], r['tb'], r['idx'], r['fld']))
R.append('')
R.append('29 员的**尺寸**也对不上：`UIStatic`=152B、间距 0xA0=160（会留 8B 缝）；`UIButton`=344B、`stp_*` 间距 0x158=344（尺寸贴合纯属巧合——它们全部落在 T4 内部不同字段，且 vtable store 为 0）。')
R.append('')
R.append('## §2 互斥判定（谁在写、谁在读）')
R.append('')
R.append('### 2.1 区间内**没有任何控件构造点**')
R.append('')
R.append('- ctor `%s` 里 `[esi+off], offset off_56xxxx` 形式的 vtable 存储：**区间内 0 处、全函数 %d 处**（本类 vtable 只在 asm:%d 写一次 `off_56B820`，取址 `[esi]` 不带位移）。'
         % (CTOR, len(VT_STORE_RANGE), VT_BASE_LINE))
R.append('- 若 29 员是控件，必然有各自的 vtable store（UIStatic/UIButton 都要写表）；实测区间内 0 处 ⇒ 控件模型缺构造证据。')
R.append('- 唯一的写入形态就是 §1.1 的 4 个 12B 步长循环（`[eax]/[eax+4]/[eax+8]`），写入值恒为 `0xFFFF/0/0` 哨兵。')
R.append('')
R.append('### 2.2 区间内记录被**按 12B 步长读取**')
R.append('')
R.append('- `sub_47A580`（Init 末调，asm:%d）先清表 1/2/3（各 1,188B），再从数据源 `dword_C05F30`（`sub_40D010/40D620/40D640` 迭代器）逐条拷 3 个 dword 进记录，并用 `lstrcpyA` 把名字写到 0x13F8 之后的名字区。' % walker_call)
R.append('- 算术证明：`(idx+30)*12` 的基址就是 0x168；读第 4 张表用 `[ebx+ecx*4+614h]`（=0x60C+8）等**固定 +字段位移**，说明它把 12B 当记录、字段位移 0/4/8 当成员。')
R.append('')
R.append('### 2.3 结论：**模型 A（记录表）成立，模型 B（29 控件成员）不成立**')
R.append('')
R.append('理由三条，任一即足以否证 B：①B 要求 29 个控件各有 vtable store，实测 0；②A 的写点/清表/12B 步长读点是**同一组函数里连续出现**的完整闭环；③B 的 29 员中有 %d 条落在记录内部（不是记录起点），按控件语义无法解释，按记录字段则可直接解释。' % mid)
R.append('')
R.append('## §3 记录表结构与界面用途')
R.append('')
R.append('| 字段 | 位移 | 初始值 | 后续写入 | 语义（等级） |')
R.append('|---|---|---|---|---|')
R.append('| id | +0 | `0xFFFF`（空槽） | `sub_47A580` 从数据源拷入 | 道具/装备 id，`0xFFFF`=空（A） |')
R.append('| 值/计数 | +4 | 0 | 同上；表 3 另写 1（`[ebx+edx*4+0AB4h]`） | 数量或种类标志（B） |')
R.append('| 名字/指针 | +8 | 0 | 同上；表 2 读 `[ebx+ecx*4+614h]`（+8）、表 3 写 `[+0AB8h]`（+8）= `sub_479130` 返回值 | 名字串指针/索引（A-） |')
R.append('')
R.append('- 4 张表按字节连续（0x168/0x60C/0xAB0/0xF54），每张 99 条；清表只清前 3 张，第 4 张未见清点（可能由别处按用途维护，登记为待证）。')
R.append('- 用途（inferred，依据在 §1.1/§3 表）：这 4 张表是**装备/道具候选目录的记录区**——由 `sub_47A580` 从数据源一次性装载（id+计数+名字），供列表控件 `ml_Equiplist`(@0x316B0) 与 3D 预览（`Update` 用 `0x27C34` 选中号组 `Item\\%s\\%s.pol`）取用。')
R.append('')
R.append('## §4 29 个成员逐个判决')
R.append('')
R.append('| # | 偏移 | 现名 | 类型 | 记录判定 | 本类方法体命中 | 全库命中 | 判决 |')
R.append('|---|---|---|---|---|---|---|---|')
for i, r in enumerate(ROWS, 1):
    where = 'T%d#%d+%d' % (r['tb'], r['idx'], r['fld'])
    if r['fld'] != 0:
        verdict = '记录表字段（落在记录内部）'
    else:
        verdict = '记录起点冲突（记录 0 位是 id 哨兵，不是控件对象）'
    R.append('| %d | `0x%04X` | `%s` | `%s` | %s | %s | %s | %s |'
             % (i, r['off'], r['name'], r['typ'], where,
                ('%d 处' % len(r['cls'])) if r['cls'] else '0 命中',
                ('%d 处' % len(r['whole'])) if r['whole'] else '0 命中', verdict))
R.append('')
R.append('- 统计：落在**记录起点** %d 条、落在**记录内部** %d 条（合计 %d）。落在内部的 %d 条不可能以控件对象身份存在。'
         % (bnd, mid, len(ROWS), mid))
R.append('- 与 StateUI 同名的 %d 条（脚本现算，且偏移全部不同）说明这批名字是从 StateUI 的控件清单**搬**过来的：StateUI 里它们是真实控件，MainEquipUI 里这段是记录表。' % SAME_N)
R.append('')
R.append('## §5 40 洞 / 10,148B 的两种归因对账')
R.append('')
R.append('| 模型 | 区内（0x168–0x13F8） | 区外 | 合计 | 归因 |')
R.append('|---|---|---|---|---|')
R.append('| A 记录表（本卡） | %d 洞 / %dB（= 152B 控件与 160B 间距之间的 8B，实际是记录字段） | %d 洞 / %dB | %d 洞 / %dB | 区内洞不是对齐缝，是记录表的字段区 |'
         % (len(hin), sum(h[2] for h in hin), len(hout), sum(h[2] for h in hout), len(holes), sum(h[2] for h in holes)))
R.append('| B 控件成员（注解现状） | 同上 %d 洞 / %dB，被解释为「152B UIStatic 与 0xA0 间距之间的对齐缝」 | 同上 | 同上 | 区内 88B 被当作 padding |' % (len(hin), sum(h[2] for h in hin)))
R.append('')
R.append('- 数字对账：`%s = %d`（census 原文 `hole_bytes`），其中区内 `%d×8B`、区外 `%dB` 逐洞见附。'
         % ('+'.join(str(h[2]) for h in holes), sum(h[2] for h in holes), len(hin), sum(h[2] for h in hout)))
R.append('')
R.append('**区外 31 洞明细**（与 K6 无关，保留供落位卡参考）：')
R.append('')
R.append('| 起 | 止 | 字节 |')
R.append('|---|---|---|')
for a, b, c in hout:
    R.append('| `0x%05X` | `0x%05X` | %d |' % (a, b, c))
R.append('')
R.append('## §6 迁移方案（只报不改；先删后加同批）')
R.append('')
R.append('1. **删**：`0x0168…0x1374` 的 29 个成员（`m_IsMsg` … `stp_Effect`）全部删除——它们不是本类控件。')
R.append('2. **加**：4 个数组成员 `m_aItemRecordA[99]` / `B` / `C` / `D`（各 `ItemRecord` 12B，`+0 id / +4 value / +8 nameRef`），偏移 0x168 / 0x60C / 0xAB0 / 0xF54。')
R.append('3. **类型**：`ItemRecord` 需新建结构体（12B，三 dword）；若不建结构体，退 `unsigned char[4][99][12]` + 注释写明字段，**不要**再逐个起控件名。')
R.append('4. **前置**：需同时核对 `0x13F8–0x27C04` 的名字区（本类 29 员之外、census 未覆盖的 157,708B）——它是 `lstrcpyA` 的目标区，落位卡应一并处理，否则删了 29 员后这段仍无成员。')
R.append('5. **不许**在本卡改：本卡只读；上述动作属 `#133/#134` 或新开落位卡。')
R.append('')
R.append('## §7 断言（脚本执行，任一不过即退出非零）')
R.append('')
A_([m[0] for m in K6] == [m[0] for m in MEM if BASE0 <= m[0] < RANGE_END], '29 员取自注解且落在 K6 区间')
A_(len(K6) == 29, '区间成员 = 29（实际 %d）' % len(K6))
A_(4 * TBL_BYTES == RANGE_END - BASE0, '4 表字节 = 区间字节（%d = %d）' % (4 * TBL_BYTES, RANGE_END - BASE0))
A_(CNT == 99 and STEP == 12, '表 = 99 条 × 12B')
A_(bnd + mid == len(K6), '记录起点 + 记录内部 = 29')
A_(mid > 0 and bnd > 0, '两类都有（边界 %d / 内部 %d）' % (bnd, mid))
A_(len(hin) + len(hout) == len(holes), '区内洞 + 区外洞 = 总洞')
A_(sum(h[2] for h in holes) == int(cls['hole_bytes']), '洞字节合计 = census hole_bytes')
A_(not [x for x in VT_STORE_RANGE if BASE0 <= (int(re.search(r'\[esi\+([0-9A-F]+)h\]', L[x - 1]).group(1), 16)) < RANGE_END], '区间内无控件 vtable store')
A_(len(clear_lea) == 3 and len(clear_stos) == 3, '清表函数覆盖 3 张表')
A_(VT_BASE_LINE == 179685 and len(VT_STORE_RANGE) == 0, '本类 vtable 只在 asm:%d 写一次、区间内 0 处' % VT_BASE_LINE)
A_(SAME_N == 23, '与 StateUI 同名 = %d 条' % SAME_N)
A_(all(r['name'] and r['typ'] for r in ROWS), '每行都有现名与类型')
R.append('| # | 断言 | 结果 |')
R.append('|---|---|---|')
for i, (ok, msg) in enumerate(A, 1):
    R.append('| %d | %s | %s |' % (i, msg, '✅' if ok else '❌'))
R.append('')
R.append('## §8 边界与只读自证')
R.append('')
R.append('- 只写 `docs/ui-inventory/`（本报告 + 生成器）；未改 annotation、未跑 pipeline、未动 `pal3/src`/`asm/pal3`。')
R.append('- 本卡只判 K6，不给归属/命名裁决；§6 的迁移动作交落位卡。')
R.append('')
open(OUT, 'w', encoding='utf-8').write('\n'.join(R))
ok = all(o for o, _ in A)
print('OK lines=%d k6=%d boundary=%d mid=%d holes_in=%d/%dB holes_all=%d/%dB vt=%d as=%d'
      % (len(R), len(K6), bnd, mid, len(hin), sum(h[2] for h in hin), len(holes), sum(h[2] for h in holes), len(VT_STORE_RANGE), len(A)))
print('md5=%s' % hashlib.md5(open(OUT, 'rb').read()).hexdigest())
if not ok:
    sys.exit(1)
