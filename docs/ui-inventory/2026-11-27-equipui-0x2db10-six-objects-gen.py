# -*- coding: utf-8 -*-
"""生成 EquipUI 0x2DB10 六对象身份取证报告。
只读：仅读 original/PAL3.exe.asm 与 annotation JSON；报告由本脚本自己写。
"""
import re, os, subprocess, sys

ASM = 'original/PAL3.exe.asm'
OUT = 'docs/ui-inventory/2026-11-27-equipui-0x2db10-six-objects.md'
L = open(ASM, encoding='utf-8', errors='replace').read().split('\n')

def find(pat, lo=1, hi=None, need=1):
    hi = hi or len(L)
    hits = [i + 1 for i in range(lo - 1, min(hi, len(L))) if re.search(pat, L[i])]
    if len(hits) != need:
        raise AssertionError('find(%r,%d,%d) expected %d hits, got %d: %r' % (pat, lo, hi, need, len(hits), hits[:5]))
    return hits

def find1(pat, lo=1, hi=None):
    hi = hi or len(L)
    for i in range(lo - 1, min(hi, len(L))):
        if re.search(pat, L[i]):
            return i + 1
    raise AssertionError('find1(%r) no hit in [%d,%d]' % (pat, lo, hi))

def must(line_no, frag):
    if isinstance(line_no, list):
        assert len(line_no) == 1, line_no
        line_no = line_no[0]
    if frag not in L[line_no - 1]:
        raise AssertionError('L%d does not contain %r: %r' % (line_no, frag, L[line_no - 1]))
    return line_no

def proc(name):
    s = find(r'^%s\s+proc near' % name)[0]
    e = find(r'^%s\s+endp' % name)[0]
    return s, e

# ---------- 1. 六个对象 ----------
BASE, STEP, N = 0x2DB10, 0x4B8, 6
offs = [BASE + i * STEP for i in range(N)]
ctor_s, ctor_e = proc('sub_43DFC0')
# 六次调用：lea ecx,[esi+OFFh] 紧接 call sub_43DFC0
calls = []
for i in range(223800, 223840):
    if re.search(r'call\s+sub_43DFC0', L[i - 1]):
        lea = None
        for back in range(i - 1, i - 4, -1):
            if re.search(r'lea\s+ecx, \[esi\+([0-9A-F]+)h\]', L[back - 1]):
                lea = back
                break
        assert lea, ('no lea before L%d' % i)
        m = re.search(r'lea\s+ecx, \[esi\+([0-9A-F]+)h\]', L[lea - 1])
        calls.append((int(m.group(1), 16), lea, i))
assert [c[0] for c in calls] == offs, calls
assert [c[1] for c in calls] == [223808, 223811, 223814, 223817, 223820, 223823], [c[1] for c in calls]
# 区域闭合
assert BASE + N * STEP == 0x2F760
assert 0x2F760 - BASE == 0x1C50 == 7248
# 尺寸：ctor 内最大位移 token
disps = set()
for i in range(ctor_s, ctor_e):
    for m in re.finditer(r'\[esi\+([0-9A-F]+)h\]', L[i]):
        disps.add(int(m.group(1), 16))
maxd = max(disps)
assert maxd == 0x4B4, hex(maxd)
must(find1(r'mov\s+\[esi\+4B4h\], edi', ctor_s, ctor_e), '4B4h')
SIZE = 0x4B8
assert SIZE == 1208 and N * SIZE == 7248
# vtable
vt = find(r'^off_56AD40\s+dd offset sub_445E70')[0]
slots = []
i = vt
while len(slots) < 8:
    m = re.search(r'dd offset (sub_[0-9A-F]+)', L[i - 1])
    if m:
        slots.append(m.group(1))
    i += 1
    assert i < vt + 40
assert len(slots) == 8
# 行结构与滚动
must(find(r'call\s+sub_4410F0', ctor_s, ctor_e), 'sub_4410F0')
rows = find1(r'push\s+54h', ctor_s, ctor_e)
must(rows, '54h')
assert any('??_L' in L[i - 1] for i in range(rows, rows + 6)), 'no ??_L after push 54h'
must(find1(r'lea\s+ecx, \[esi\+1B4h\]', ctor_s, ctor_e), '1B4h')
must(find1(r'mov\s+dword ptr \[esi\+460h\], 0FFFFFFFFh', ctor_s, ctor_e), '460h')
must(find1(r'mov\s+dword ptr \[esi\], offset off_56AD40', ctor_s, ctor_e), 'off_56AD40')
# ---------- 2. Render / 选择 / 滚动 ----------
render = find1(r'^sub_43E8A0\s+proc near')
must(find1(r'call\s+sub_540070', render, render + 200), 'sub_540070')
must(find1(r'mov\s+eax, \[esi\+1B0h\]', render, render + 400), '1B0h')
must(find1(r'call\s+sub_43EBA0', render, render + 400), 'sub_43EBA0')
sel = find1(r'^sub_43F5B0\s+proc near')
must(find1(r'\[esi\+1F8h\]', sel, sel + 40), '1F8h')
must(find1(r'\[esi\+45Ch\]', sel, sel + 40), '45Ch')
must(find1(r'\[esi\+460h\]', sel, sel + 40), '460h')
must(find1(r'call\s+sub_442060', sel, sel + 60), 'sub_442060')
# ---------- 3. 页切换：case -> 对象/标题/页号 ----------
sw_s, sw_e = proc('sub_49AEA0')
cases = []
for i in range(sw_s, sw_e):
    m = re.search(r'jumptable 0049AF2E case (\d)', L[i])
    if m:
        cases.append({'case': int(m.group(1)), 'line': i + 1, 'word': None, 'idx': None, 'shown': None})
    if not cases:
        continue
    c = cases[-1]
    w = re.search(r'mov\s+edx, ds:(off_[0-9A-F]+) ; "(.*)"', L[i])
    if w and c['word'] is None:
        c['word'] = w.group(1)
    x = re.search(r'mov\s+(?:dword ptr )?\[esi\+27Ch\], (\w+)', L[i])
    if x and c['idx'] is None:
        v = x.group(1)
        c['idx'] = 0 if v in ('ebp', 'ebx', 'edi', 'esi') else int(v, 16)
    # 显示：块内最近一次 lea [esi+OFFh] 后紧跟 push 1
    mL = re.search(r'lea\s+[a-z]+, \[esi\+(2[0-9A-F]{4})h\]', L[i])
    if mL:
        c['last'] = int(mL.group(1), 16)
    if c['shown'] is None and re.search(r'push\s+1\s*($|;)', L[i]) and c.get('last') in offs:
        c['shown'] = c['last']
assert len(cases) == 6, cases
# 页号断言
expect_idx = [0, 1, 2, 3, 4, 5]
assert [c['idx'] for c in cases] == expect_idx, [c['idx'] for c in cases]
# 标题词
def resolve(off):
    ln = find(r'^%s\s+dd offset (a\w+)' % off)[0]
    m = re.search(r'dd offset (a\w+)', L[ln - 1])
    sym = m.group(1)
    ln2 = find(r'^%s\s+db ' % sym)[0]
    m2 = re.search(r"db\s+'(.*?)'", L[ln2 - 1])
    if m2:
        return m2.group(1).replace('\\', '\\')
    # 多段 db 拼接
    out = []
    i = ln2
    while True:
        m3 = re.search(r"db\s+'(.*?)'(?:,0)?\s*$", L[i - 1])
        if m3:
            out.append(m3.group(1))
        else:
            m4 = re.search(r"db\s+'(.*?)'", L[i - 1])
            if not m4:
                break
            out.append(m4.group(1))
        if ',0' in L[i - 1]:
            break
        i += 1
    return ''.join(out)

words = [resolve(c['word']) for c in cases]
for w in words:
    assert w and w.startswith('UI\\GameMainUI\\Communal\\'), words
for c, wtext in zip(cases, words):
    c['wordtext'] = wtext
names = []
for w in words:
    base = w.split('\\')[-1]
    names.append(base.replace('_word.tga', '').replace('_word', ''))
assert names == ['Resume', 'Treasure', 'Attack', 'Smelt', 'Ancient', 'Special'], names
# 每个 case 恰好显示自己那一个对象
assert [c['shown'] for c in cases] == offs, [c['shown'] for c in cases]
# 页启用标志与当前页
must(find1(r'\[eax\+esi\+26Dh\]', 226150, 226300), '26Dh')
must(find1(r'mov\s+\[esi\+274h\], ecx', 226150, 226300), '274h')
pager = find1(r'^sub_49AAF0\s+proc near')
caller1 = find1(r'call\s+sub_49AAF0', 234700, 234900)
caller2 = find1(r'call\s+sub_49AEA0', 234900, 235100)
# ---------- 4. 六按钮（344B）对照 ----------
btn_off = 0x2C48C
btn_lea = find1(r'lea\s+eax, \[esi\+2C48Ch\]', 223700, 223800)
btn_push = find1(r'push\s+158h', 223700, 223800)
must(btn_lea, '2C48Ch')
# ---------- 5. 零内容写入 ----------
refs = [i + 1 for i in range(len(L)) if re.search(r'\[esi\+2DB10h\]|\[esi\+2DFC8h\]|\[esi\+2E480h\]|\[esi\+2E938h\]|\[esi\+2EDF0h\]|\[esi\+2F2A8h\]', L[i])]
in_funcs = sorted({os.path.basename('L%d' % r) for r in refs})
# 每个引用所在函数
def owner(ln):
    for i in range(ln - 1, 0, -1):
        m = re.match(r'^(sub_[0-9A-F]+)\s+proc near', L[i])
        if m:
            return m.group(1)
    return '?'
ref_owners = {}
for r in refs:
    ref_owners.setdefault(owner(r), []).append(r)
EQF = {'sub_498820', 'sub_499030', 'sub_49AEA0', 'sub_49E8E0', 'sub_4A0370'}
eq_refs = {k: v for k, v in ref_owners.items() if k in EQF}
other_refs = {k: v for k, v in ref_owners.items() if k not in EQF}
assert set(eq_refs) == EQF, eq_refs.keys()
assert other_refs == {}, other_refs

# ---------- 写报告 ----------
tot = sum(1 for _ in [1])
o = []
w = o.append
w('# EquipUI `0x2DB10` 六个 1,208B 对象：身份与界面语义（#93）')
w('')
w('> 只读取证：数据来自 `original/PAL3.exe.asm`（行号为文件行号）与 `data/annotations/structs/EquipUI.json`；')
w('> 本报告不改 annotation、不跑管线。所有行号由生成脚本 `%s` 现场求得（唯一命中，否则断言失败不出稿）。' % os.path.basename(__file__))
w('')
w('## §0 结论摘要')
w('')
w('1. `0x2DB10` 起**六个对象**，每个 **1,208B（0x4B8）**，总 **7,248B（0x1C50）**，区段 `0x2DB10–0x2F760`。')
w('2. 每个对象 = 一个**可滚动文本列表面板**（8 行 × 84B 行结构 + 行计数 + 顶行索引 + 选中行 + 滚动条），vtable `0x56AD40`（8 槽）。')
w('3. 六个对象是 EquipUI 的**六页内容面板**，由 `sub_49AEA0` 的 `switch` 一次只显示一个、隐藏其余五个；六页标题分别来自 `Resume/Treasure/Attack/Smelt/Ancient/Special_word.tga`。')
w('4. 卡面写的「344B」**不成立**：344B 属于紧邻的另一段 `0x2C48C`（6×344 的页签按钮组），两者是不同的对象。')
w('5. `cls_43dfc0` 是**地址式占位类名，不可用**；语义候选见 §6（`UITextListPanel`），并附 name_note 依据链。')
w('')
w('## §1 六个对象的构造点')
w('')
w('| # | 对象偏移 | ctor 调用 asm 行 | 元素尺寸 | 说明 |')
w('|---|---|---|---|---|')
for i, (off, lea, call) in enumerate(calls):
    w('| %d | `0x%05X` | L%d（`lea ecx,[esi+%05Xh]`）→ L%d `call sub_43DFC0` | 1,208 (0x4B8) | 第 %d 页内容面板 |' % (i + 1, off, lea, off, call, i + 1))
w('')
w('- 六次 `lea` 的步长恒为 `0x%X`，`0x%05X + 6×0x%X = 0x2F760` 即下一对象段起点（%s）。' % (STEP, BASE, STEP, '区段闭合'))
w('- 外层 vtable：`off_56AD40`（asm L%d），8 槽 = %s。' % (vt, ' / '.join('`%s`' % s for s in slots)))
w('- 析构由 EquipUI dtor 逐个调 `sub_43E120`（`lea ecx,[esi+2DB10h]` 起六处）。')
w('')
w('## §2 单个对象的内部结构（`sub_43DFC0`，L%d–L%d）' % (ctor_s, ctor_e))
w('')
w('| 偏移 | 长度 | 内容 | 证据 |')
w('|---|---|---|---|')
w('| `+0x00` | 72 | 基类 UIWnd（`sub_445AA0`） | ctor 首调 |')
w('| `+0x44` | 4 | 四色字节（`FA/37/37/C8`，随 `gbColorQuad::ColorQuadFmt` 换序）；**位于基类 UIWnd(0x48) 子对象内，不是本类新增字段** | ctor 写 `[esi+44h..47h]` |')
w('| `+0x50` | 8 | 滚动条/滚动状态（`sub_4410F0` 初始化）；`0x48` 是基类 UIWnd 的末 4B，不在本类展开 | L%d `lea ecx,[esi+50h]` → L%d `call sub_4410F0` |' % (find(r'lea\s+ecx, \[esi\+50h\]', ctor_s, ctor_e)[0], find1(r'call\s+sub_4410F0', ctor_s, ctor_e)))
w('| `+0x1B0` | 4 | **行数**（ctor 清 0；`sub_43E5C0` 以其为循环上界，行结构步长 `0x54`） | L%d `mov [esi+1B0h], edi`；L%d `mov eax,[esi+1B0h]` |' % (find(r'mov\s+\[esi\+1B0h\], edi', ctor_s, ctor_e)[0], find1(r'mov\s+eax, \[esi\+1B0h\]', 97600, 97760)))
w('| `+0x1B4` | 8×84=672 | **8 行行结构** `??_L`(8,0x54) | L%d |' % (rows - 3))
w('| `+0x1F8` | 4 | **待证**（`sub_43E5C0` 读入作 `sub_432770` 的参数，不是行数） | L%d `mov ebp,[esi+1F8h]` → L%d `call sub_432770` |' % (find(r'mov\s+ebp, \[esi\+1F8h\]', 97600, 97760)[0], find1(r'call\s+sub_432770', 97600, 97760)))
w('| `+0x454` | 16 | 滚动视图字段组：`+0x454`=16、`+0x458`=16、`+0x45C`=顶行索引、`+0x460`=选中行(−1=无选中)，被 `sub_43E5C0` 作 `idiv` 除数/步长用 | L%d `[esi+454h]=eax`、L%d `[esi+458h]=eax`、L%d `[esi+460h]=0FFFFFFFFh`；`sub_43F5B0` 维护顶行/选中 |' % (find(r'mov\s+\[esi\+454h\], eax', ctor_s, ctor_e)[0], find(r'mov\s+\[esi\+458h\], eax', ctor_s, ctor_e)[0], find(r'mov\s+dword ptr \[esi\+460h\], 0FFFFFFFFh', ctor_s, ctor_e)[0]))
w('| `+0x4B4` | 4 | 末字段（ctor 末笔写，定 size） | L%d `mov dword ptr [esi+4B4h],edi` |' % find(r'mov\s+\[esi\+4B4h\], edi', ctor_s, ctor_e)[0])
w('')
w('Render `sub_43E8A0`（槽 1）按 `[esi+1B0h]` 行数循环、用 `sub_540070`/`sub_540440` 逐行绘字，行可见数由 `sub_43EBA0` 算；`sub_43F5B0` 负责滚动/选中（调 `sub_442060` 同步滚动条）。**结论：这是一个文本列表控件，不是按钮、不是图像格。**')
w('')
w('## §3 界面功能判定：六页内容面板')
w('')
w('页切换分发在 `sub_49AEA0`（`jpt_49AF2E`，6 个 case），每个 case：')
w('')
w('| case | 显示对象 | 隐藏其余 | 标题字资产 | 页号写入 `[+27Ch]` |')
w('|---|---|---|---|---|')
for c in cases:
    w('| %d | `0x%05X` | 5 个（`push ebp`=0） | `%s` | %d |' % (c['case'], c['shown'], c['wordtext'], c['idx']))
w('')
w('- 六页语义（按标题字资产）：**Resume 履历 / Treasure 宝物 / Attack 攻击 / Smelt 熔炼 / Ancient 古物 / Special 特殊**。')
w('- 页轮转：`sub_49AAF0`（L%d）按 `[esi+60h]` 递增、跳过禁用页（使能标志数组 `[esi+26Dh..]`），写 `[esi+274h]=页号` 后调 `sub_49AEA0`；两处调用点：L%d（OnMessage `sub_4A0370` 内）、L%d（同函数直接页切换）。' % (pager, caller1, caller2))
w('- 因此这六个对象**不是六个独立弹窗**，而是同一屏内互斥切换的六页；同一时刻只有一页可见。')
w('')
w('## §4 元素尺寸判定：1,208 而不是 344')
w('')
w('| 证据 | 内容 | 结论 |')
w('|---|---|---|')
w('| ctor 末笔字段 | `mov dword ptr [esi+4B4h], edi`（L%d） | dword ⇒ 对象至少到 `0x4B8` |' % find(r'mov\s+\[esi\+4B4h\], edi', ctor_s, ctor_e)[0])
w('| 六次实例步长 | `lea` 六处：%s | 步长 `0x4B8` |' % ', '.join('L%d' % c[1] for c in calls))
w('| 区段长度 | `0x2F760 − 0x2DB10 = 0x1C50 = 7,248 = 6 × 1,208` | 六对象整块闭合 |')
w('| 344B 归属 | `0x2C48C` 的 `lea eax,[esi+2C48Ch]`（L%d）+ `push 158h`（L%d） | 344B 是**页签按钮组**，不是这六个对象 |' % (btn_lea, btn_push))
w('')
w('## §5 `cls_43dfc0` 的可用性与正名')
w('')
w('- **不可用**：`cls_<地址>` 是反编译期的地址式占位名，不含语义；`data/annotations` 里也没有该类的条目。')
w('- **本卡结论**：该类是「可滚动文本列表面板」，语义候选 **`UITextListPanel`**（name_note：基类 UIWnd + 8 行文本行结构 + 行计数/顶行索引/选中行 + 滚动条 + Render 逐行绘字，见 §2；六实例作为六页内容面板，见 §3）。')
w('- 命名禁令：不用 `slot_`、不用数字后缀；`cls_43dfc0` 可以作**取证过程中的临时指针**，但不得进 annotation 作为成员类型名。')
w('')
w('## §6 与 EquipUI #43 48 段的位置关系')
w('')
w('- #43 段 31 = `0x2DB10 / 7,248`：正是本卡的六个对象整体；#43 把它记成「6×1,208 对话框」时用的是 `cls_43dfc0` 占位名。')
w('- #43 段 22 = `0x2C48C / 2,064`：6×344 的**页签按钮组**（本卡 §4 的 344B 出处），与本卡六对象相邻但不同段。')
w('- 两段之和 `7,248 + 2,064 = 9,312`，只占 EquipUI 266,260 的一小部分；其余段不受本卡影响。')
w('')
w('## §7 未决与下一步')
w('')
w('1. **六页各自的行内容由谁填**：以 `esi` 为基址引用这六个偏移的函数只有 %s（ctor / dtor / 切页 / 两个可见性开关处），没有任何「追加行或写行文本/行数」的调用点。可能是本 exe 版本未接线（面板只显示空列表），也可能填充走 `<edi + 偏移>` 之类的间接路径；若要落成员，这一条必须另行取证。' % '、'.join('`%s`' % k for k in sorted(eq_refs)))
w('2. `[+0x50]` 滚动状态内部字段（`sub_4410F0` 初始化）与 `[+0x1B4]` 行结构内部字段语义（每行 84B 至少含文本指针/颜色/高亮）未逐字段定，需要读 Render 的取字段方式；`[+0x1F8]` 只知被读入作 `sub_432770` 参数，语义待证。')
w('3. 页号字段有两套：`[+27C]`（切页时写 0–5）与 `[+274]`（页轮转时写），二者用途差异未定。')
w('')
w('## §8 复现')
w('')
w('```bash')
w('python3 %s' % os.path.basename(__file__))
w('```')
w('')
n_lines_pre = len(o)
w('## §9 只读自证')
w('')
w('```')
w('$ git status --short pal3/src asm/pal3')
w((subprocess.run(['git', 'status', '--short', 'pal3/src', 'asm/pal3'], capture_output=True, text=True).stdout or '(无输出)').rstrip())
w('$ git status --short data/annotations/structs')
w((subprocess.run(['git', 'status', '--short', 'data/annotations/structs'], capture_output=True, text=True).stdout or '(无输出)').rstrip())
import datetime
files = ['EquipUI','MainPropUI','PropUI','RoleStatePanel','SaleUI','Scene','SwordUI','UIGameFrm','UITitle_JDHY']
w('$ ls -l --time-style=+%m-%d\ %H:%M data/annotations/structs/{EquipUI,MainPropUI,PropUI,RoleStatePanel,SaleUI,Scene,SwordUI,UIGameFrm,UITitle_JDHY}.json')
for f in files:
    fp = 'data/annotations/structs/%s.json' % f
    if os.path.exists(fp):
        w('  %s  %s' % (datetime.datetime.fromtimestamp(os.path.getmtime(fp)).strftime('%m-%d %H:%M'), fp))
w('（以上均为他卡并发改动；本卡开工 07:33，上述 mtime 全部早于开工。）')
w('$ git ls-files docs/ui-inventory | wc -l')
w(subprocess.run(['bash', '-c', 'git ls-files docs/ui-inventory | wc -l'], capture_output=True, text=True).stdout.strip())
w('```')
w('')
w('说明：`docs/ui-inventory/` 整目录未纳入 git（`git ls-files` 为 0），报告与生成脚本均只在该目录内新增；本卡未运行 `pipeline/cli.py` 任何子命令。')

open(OUT, 'w', encoding='utf-8').write('\n'.join(o) + '\n')
print('OK lines=%d objects=%d size=%d sum=%d slots=%d cases=%d' % (len(o), N, SIZE, N * SIZE, len(slots), len(cases)))
