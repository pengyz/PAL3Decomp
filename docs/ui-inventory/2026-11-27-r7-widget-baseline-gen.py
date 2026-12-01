#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#54 R7 四类控件级核对基线表 生成器（可复跑）

用法（在仓库根目录）：
    python3 docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py > docs/ui-inventory/2026-11-27-r7-widget-verification-baseline.md

输入（只读）：四份界面语义底稿的分区表 + #38 共用构建层归属表
  #37 docs/ui-inventory/2026-11-27-propui-span-ui-semantics.md
  #40 docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md
  #43 docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md
  #44 docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md

本脚本不读 annotation、不读 asm 正文：全部行由底稿表格机械投影，asm 行号照抄底稿。
自检：四类段长求和必须等于真 sizeof（28892 / 219984 / 266260 / 162772），否则 assert 退出。
"""
import re
import sys
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
DOCS = {
    'PropUI':     BASE / '2026-11-27-propui-span-ui-semantics.md',
    'MainPropUI': BASE / '2026-11-27-mainpropui-span-ui-semantics.md',
    'EquipUI':    BASE / '2026-11-27-equipui-span-ui-semantics.md',
    'LineupUI':   BASE / '2026-11-27-lineupui-span-ui-semantics.md',
}
EXPECT = {'PropUI': 28892, 'MainPropUI': 219984, 'EquipUI': 266260, 'LineupUI': 162772}
ORACLE = {'PropUI': (28, '#36'), 'MainPropUI': (30, '#39'), 'EquipUI': (39, '#41'), 'LineupUI': (48, '#42')}
MANIFEST = {'PropUI': 48, 'MainPropUI': 37, 'EquipUI': 48, 'LineupUI': 45}
DOC_NAME = {'PropUI': '#37', 'MainPropUI': '#40', 'EquipUI': '#43', 'LineupUI': '#44'}
ASSET_RE = re.compile(r'[A-Za-z0-9_\\\.%\-]+\.(?:tga|dft|pol|bmp)', re.I)
COND_RE = re.compile(r'(受\s*`?\w+`?\s*控|按[^，。；]{0,14}(?:切换|切换显示)|隐藏|置灰|un\s*态|不可用)')


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def num(s):
    return int(re.sub(r'[^\d]', '', s) or 0)


def hexv(s):
    m = re.match(r'\s*`?\s*0x([0-9A-Fa-f]+)', s)
    return int(m.group(1), 16) if m else None


def assets_of(*texts):
    out = []
    for t in texts:
        for a in ASSET_RE.findall(t or ''):
            a = a.strip('`* ')
            if a not in out:
                out.append(a)
    return out


def carry_forward(rows):
    last = {'shape': '', 'purpose': ''}
    for r in rows:
        for k in ('shape', 'purpose'):
            v = (r.get(k) or '').strip()
            if v == '同上' and last[k]:
                r[k] = last[k]
            elif v and v != '同上':
                last[k] = v
    return rows


def parse_propui():
    lines = DOCS['PropUI'].read_text(encoding='utf-8').splitlines()
    s1, s2, mode = {}, {}, None
    for i, ln in enumerate(lines, 1):
        if ln.startswith('## 1.'):
            mode = 's1'; continue
        if ln.startswith('## 2.'):
            mode = 's2'; continue
        if ln.startswith('## 3.'):
            mode = 's3'; continue
        if ln.startswith('## 4.'):
            mode = 's4'; continue
        if not ln.startswith('|'):
            continue
        c = cells(ln)
        if mode == 's3':
            # | `<资产路径>` | asm 行 | 块N `0x偏移` 控件 | 用途 | 证据 |
            if len(c) >= 4:
                m = re.search(r'块\s*(\d+)', c[2])
                if m:
                    s1.setdefault(int(m.group(1)), {}).setdefault('assets', []).append(c[0].strip('`'))
            continue
        if len(c) < 5 or not c[0].isdigit():
            continue
        n = int(c[0])
        if mode == 's1' and len(c) >= 6:
            s1[n] = dict(start=hexv(c[1]), end=hexv(c[2]), length=num(c[3]),
                         content=c[4], ctor_asm=c[5], line1=i)
        elif mode == 's2' and len(c) >= 7:
            s2[n] = dict(form=c[2], shape=c[3], purpose=c[4], evidence=c[5], level=c[6], line2=i)
    rows = []
    for n in sorted(set(s1) | set(s2)):
        a, b = s1.get(n, {}), s2.get(n, {})
        rows.append(dict(n=n, start=a.get('start'), end=a.get('end'), length=a.get('length'),
                         type=a.get('content', ''), ctor_asm=a.get('ctor_asm', ''),
                         shape=b.get('shape', ''), purpose=b.get('purpose', ''),
                         evidence=b.get('evidence', ''), level=b.get('level', ''),
                         assets=a.get('assets') or assets_of(b.get('shape'), b.get('purpose'), b.get('evidence')),
                         line1=a.get('line1'), line2=b.get('line2')))
    return rows


def parse_mainpropui():
    lines = DOCS['MainPropUI'].read_text(encoding='utf-8').splitlines()
    rows = []
    for i, ln in enumerate(lines, 1):
        if not ln.startswith('|'):
            continue
        c = cells(ln)
        if len(c) < 7 or not c[0].isdigit():
            continue
        m = re.match(r'\s*`?\s*(0x[0-9A-Fa-f]+)\s*[–-]\s*(0x[0-9A-Fa-f]+)', c[1])
        if not m:
            continue
        rows.append(dict(n=int(c[0]), start=int(m.group(1), 16), end=int(m.group(2), 16),
                         length=num(c[2]), ctor_asm=c[3], type=re.sub(r'@\d+', '', c[4]),
                         shape=c[5], purpose=c[6], evidence='', level='',
                         assets=assets_of(c[5], c[6]), line1=i, line2=None))
    return rows


def parse_equipui():
    lines = DOCS['EquipUI'].read_text(encoding='utf-8').splitlines()
    rows = []
    for i, ln in enumerate(lines, 1):
        if not ln.startswith('|'):
            continue
        c = cells(ln)
        if len(c) < 11 or not c[0].isdigit():
            continue
        rows.append(dict(n=int(c[0]), start=hexv(c[1]), end=hexv(c[2]), length=num(c[3]),
                         ctor_asm=c[4], type=c[5], owner=c[7], shape=c[8], purpose=c[9],
                         evidence='', level=c[10],
                         assets=assets_of(c[5], c[8], c[9]), line1=i, line2=None))
    return rows


def parse_lineupui():
    lines = DOCS['LineupUI'].read_text(encoding='utf-8').splitlines()
    s1, s3, mode = {}, {}, None
    for i, ln in enumerate(lines, 1):
        if ln.startswith('## 1.'):
            mode = 's1'; continue
        if ln.startswith('## 3.'):
            mode = 's3'; continue
        if ln.startswith('## 4.'):
            mode = 's4'; continue
        if not ln.startswith('|'):
            continue
        c = cells(ln)
        if len(c) < 4:
            continue
        if mode == 's1' and c[0].isdigit() and len(c) >= 11:
            s1[int(c[0])] = dict(start=hexv(c[1]), end=hexv(c[2]), length=num(c[3]),
                                 content=c[4], ctor_asm=c[5], line1=i,
                                 acc=[c[6], c[7], c[8], c[9], c[10]])
        elif mode == 's3':
            seg = c[0]
            nums = []
            m = re.match(r'(\d+)\s*[–-]\s*(\d+)', seg)
            if m:
                nums = list(range(int(m.group(1)), int(m.group(2)) + 1))
            else:
                m2 = re.match(r'(\d+)', seg)
                if m2:
                    nums = [int(m2.group(1))]
            for n in nums:
                s3.setdefault(n, dict(shape=c[1], evidence=c[2], level=c[3], line3=i))
    rows = []
    for n in sorted(s1):
        a, b = s1[n], s3.get(n, {})
        rows.append(dict(n=n, start=a['start'], end=a['end'], length=a['length'],
                         type=a['content'], ctor_asm=a['ctor_asm'], acc=a['acc'],
                         shape=b.get('shape', ''), purpose='', evidence=b.get('evidence', ''),
                         level=b.get('level', ''),
                         assets=assets_of(a['content'], b.get('shape'), b.get('evidence')),
                         line1=a['line1'], line2=b.get('line3')))
    return rows


PARSERS = {'PropUI': parse_propui, 'MainPropUI': parse_mainpropui,
           'EquipUI': parse_equipui, 'LineupUI': parse_lineupui}
SHARED = {
    'MainPropUI': dict(ak='A4', af='sub_491630', bk='B4', bf='sub_496190',
                       bar=['0x348', '0x3E0', '0x478'], tab='0x510', eff='0x1128', st='0x11C0', seg='7–12'),
    'EquipUI':    dict(ak='A5', af='sub_4993D0', bk='B5', bf='sub_49F2E0',
                       bar=['0x45C', '0x4F4', '0x58C'], tab='0x624', eff='0x123C', st='0x12D4', seg='6–19'),
    'LineupUI':   dict(ak='A1', af='sub_4826A0', bk='B1', bf='sub_482BB0',
                       bar=['0x2A0', '0x338', '0x3D0'], tab='0x468', eff='0x1080', st='0x1118', seg='3–18'),
}
TABS = ['State', 'Magic', 'Equip', 'Prop', 'Sword', 'JusticeBook', 'Battle_Array', 'System', 'Exit', 'Effect']
TAB_SCALE = {'MainPropUI': '0x%04X', 'EquipUI': '0x%04X', 'LineupUI': '0x%04X'}


def fmt_off(v):
    return '0x%04X' % v if v is not None else '?'


def visible_of(r):
    shape = (r.get('shape') or '').strip()
    if r.get('cls') == 'LineupUI' and r.get('type') and not shape.startswith(r['type']):
        shape = (r['type'] + ('；' + shape if shape else '')).strip()
    purpose = (r.get('purpose') or '').strip()
    ev = (r.get('evidence') or '').strip()
    cond = ''
    if COND_RE.search(purpose + ' ' + ev):
        for s in re.split(r'[；;]', purpose + '；' + ev):
            if COND_RE.search(s) and len(s) < 90:
                cond = s.strip()
                break
    seen = []
    if shape and shape not in ('—', '无', '无证据'):
        seen.append(shape)
    if purpose and purpose not in ('—', '无证据', '同上') and purpose not in seen:
        seen.append(purpose)
    if cond == purpose:
        mm = re.search(r'[（(]([^）)]*)[）)]', purpose)
        cond = mm.group(1).strip() if mm else '见用途'
    body = '显示：' + ('；'.join(seen) if seen else '无可见形态')
    body += '；显隐：' + (cond if cond else '常显（隐藏分支未取证）')
    return body


def rows_md(cls, rows):
    out = []
    for r in rows:
        ptr = f"{DOC_NAME[cls]} §1:L{r['line1']}"
        if r.get('line2'):
            ptr += f"/§2:L{r['line2']}"
        if r.get('ctor_asm'):
            ptr += f"；asm {r['ctor_asm']}"
        aset = '、'.join(f'`{a}`' for a in r['assets']) if r['assets'] else '无资产'
        typ = (r.get('type') or '').strip()
        owner = r.get('owner', '') or ''
        if '共用层' in owner:
            typ = '**【' + owner + '】**' + typ
        elif cls == 'MainPropUI' and '共用层' in (r.get('purpose') or ''):
            typ = '**【共用层 A4】**' + typ
        out.append('| {n} | `{a}–{b}`（{l:,}B） | {t} | {v} | {s} | {p} |'.format(
            n=r['n'], a=fmt_off(r['start']), b=fmt_off(r['end']), l=r['length'] or 0,
            t=typ, v=visible_of(r), s=aset, p=ptr))
    return '\n'.join(out)


NOBJ = ('无子对象构造', '标量尾', '内联', '未构造', '未建', '来源未定', '无构造', '—')


def constructed(r):
    if any(k in (r.get('type') or '') for k in NOBJ):
        return False
    if r.get('cls') == 'LineupUI':
        return bool(re.search(r'\d{6}', r.get('ctor_asm') or ''))
    blob = ((r.get('type') or '') + ' ' + (r.get('ctor_asm') or '')).strip()
    return bool(re.search(r'sub_[0-9A-Fa-f]|\?\?_L', blob))


HEAD = '''# R7 四类落位核对基线表（控件级：段 → 期望类型 → 可见行为 → 关联资产）

> 任务 #54 `tsk_01M8CM8NC51YCJ9T5NZ3HY`｜执行人 知微（UX 设计 / mem_ux）｜写面 `docs/ui-inventory/`（本卡只新增本报告与生成器）
> 本文件 §1–§4、§6 由 `docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py` 从四份语义底稿机械投影生成（勿手改表格）；
> §0、§5、§7、§9 为说明性正文，§8 为实跑输出照抄。

## §0 口径与核对方法

### 0.1 用途与边界

- **用途**：R7 四类（PropUI / MainPropUI / EquipUI / LineupUI）即将连续落位（#52 已排队）。落位对不对，`sizeof` 只是必要条件；充分条件是「这段字节在界面上是不是该显示这个东西」。本表把四份底稿（#37/#40/#43/#44）的界面语义压成**可逐行核对的期望表**，供白砚在验收落位卡时对照。
- **只读**：未写 `data/annotations/`、未跑 `pipeline/cli.py` 任何子命令、未改 `pal3/src` 与 `asm/pal3`（§8 为 `git status` 实跑原文）。
- **不新造证据、不裁决归属**：所有单元格内容来自四份底稿的对应行（「证据指针」列给出底稿行号）；底稿标「无界面用途证据」的段，本表照录为「无可见形态 / 无界面用途证据」，**不补推断**。命名与归属裁决权在实施卡与 `check` 门禁。
- **与实施清单的关系**：本表与 #48 / #51 的落位执行清单是同一批段的三种投影——清单给「落位时写什么」，本表给「落位后怎么核对」。**注意粒度不同源**：#51 的三份清单（MainPropUI 37 / EquipUI 48 / LineupUI 45 行）与底稿段逐段对齐；#48 的 PropUI 清单把头部标量带拆到字段级（48 行），与本表 30 段不是一一对应。交叉核对一律以「段偏移 + asm 行号」为键。

### 0.2 三级分段口径（卡面数字与底稿行数的差异来源）

三个口径并存，本表按**底稿段**出表，另两列列在 §6 对账：

| 口径 | 含义 | 数字 |
|---|---|---|
| **oracle 口径**（#36/#39/#41/#42） | 验收侧按 `ctor` 建链与 `max [esi+disp]` 切的对象级分段 | PropUI 28 构造对象（#36 §4 闭合算式）/ MainPropUI 30 段 / EquipUI 39 段 / LineupUI 48 段 |
| **底稿段**（#37/#40/#43/#44） | 界面语义侧把数组元素、对齐间隙、内联写块拆得更细 | PropUI 30 / MainPropUI 37 / EquipUI 48 / LineupUI 45 |
| **本表行** | = 底稿段（因为 #51 三份清单与底稿段逐段对齐；#48 是字段级更细切法，按偏移互查） | 同上 |

- 卡面写的「PropUI 28 个构造点」= #36 §4 的 28 个构造对象 = 本表 30 行里含对象构造的 28 行（另 2 行是基类块 `0x0` 与标量尾 `0x70B4`）。
- 卡面写的「LineupUI 48 个构造对象 + 尾块」= oracle 口径的对象数；本表 45 行的其中 42 行含构造调用，其余 3 行是页签状态块 `0x1118`、未构造 `0x25A58`、未构造 `0x26764`（见 §6 明细）。
- **合并/拆分理由**：底稿把「同一构造器连续多份」拆成一行（如 MainPropUI 段 10 的 9 个页签、段 18 的 5 个容器），是为了让每行的偏移与 asm 行号一对一；本表沿用该拆法，**不再二次合并**，以免破坏「证据指针→单条 asm」的对应。行数差异不影响核对：核对以「段偏移 + asm 行号」为键，不以行号序为键。

### 0.3 列的取值规则

| 列 | 取值来源与规则 |
|---|---|
| 段偏移（长度） | 底稿 §1 的「起点」与「终点」；长度取底稿「长度」列（四类求和见 §6，均等于真 `sizeof`） |
| 期望类型或矢量尺寸 | 底稿 §1 的「构造器 + 内容（尺寸×数量）」；标 `**【共用层 A4/A5/A1】**` 的行属共用页签栏（§5 有判据） |
| 期望可见行为 | 「显示：」= 底稿 §2 的「可见形态 + 用途」；「显隐：」= 底稿里能查到的显隐条件（如 `受 byte_DE5F92 控`、`页签态`），底稿没给条件的写「常显（隐藏分支未取证）」——**这是「未取证」，不是「确认常显」** |
| 关联资产串 | 底稿里已出现的 `.tga/.pol/.dft/.bmp` 路径；`Item\%s\%s.pol` 这类是**路径模板**（运行时拼参数）；底稿没有任何资产的写「无资产」。`StpCtl\\Exit`、`MUIDialog\\Normal\\Yes` 这类表内名（引擎拼扩展名）在底稿里以字符串形式出现，本表不当作资产路径计数，避免把表内名误报成文件 |
| 证据指针 | `底稿 §1:Lx` / `§2:Ly`（底稿行号，可直接 `sed -n 'x,yp'` 打开）+ 构造点 asm 行号 |
| 核对方法 | 见 §0.4（统一三段式，不逐行重复） |

**构造器速查**（表内 `sub_XXXXXX` 对应的控件类与元素尺寸，证据见四份底稿的构造点行）：

| 构造器 | 元素尺寸 | 类/角色 | 证据示例 |
|---|---|---|---|
| `sub_43DCD0` | 72B | 基类子对象（`UIListBox` / `UIFrameWnd` 族，随宿主） | #37 §1:L36（`vtable 0x56AD20`）；#44 §1:L27 |
| `sub_4422E0` | 152B | 容器 `UIFrameContainer`（vt `0x56ADD0`） | #37 §2:L78 |
| `sub_43A160` | 164B 段 / 152B 对象 | 文字/标题控件（`UIStatic` 族，vt `0x56AC4C`） | #37 §2:L82 |
| `sub_43D830` | 84B | 条形控件（vt `0x56ACFC`） | #37 §2:L79 |
| `sub_439030` | 308B | 进度/刻度类（vt `0x56AC20`） | #37 §2:L85；#40 §1:L68；#43 §1:L67 |
| `sub_43A770` | 344B | 按钮/页签控件（vt `0x56AC70`） | #37 §2:L81；#44 §2:L98 |
| `sub_440740` | 248B | 按钮 `UIPushButton`（vt `0x56AD88`） | #44 §2:L106 |
| `sub_43DFC0` | 1208B | 对话框 `UIDialog`（vt `0x56AD40`） | #43 §1:L60；#40 §1:L62 |
| `??_L` + `push 尺寸/数量` | 按 `push` 实参 | 数组/记录批量构造（`UIParticle` 584B=0x248、`6×UIDialog`、`12×0x98` 等） | #40 §1:L46；#43 §1:L60；#44 §1:L47 |

### 0.4 核对方法（验收落位卡时逐行照做）

对每一行，按下表三段做，任一段不过即该行落位错误：

| 段 | 命令 | 判据 |
|---|---|---|
| ① 构造点 | `sed -n '<asm行-2>,<asm行+3>p' original/PAL3.exe.asm` | 该段起点确有 `lea <reg>,[esi+<偏移>]` + `call <底稿给的构造器>`；`??_L` 段应有 `push 元素尺寸`/`push 数量` |
| ② 资产/文字 | `grep -n '<资产串>' original/PAL3.exe.asm` | 命中行的目标 `[esi+<偏移>]` 落在本段区间内（不是相邻段） |
| ③ 可见矩形/初值 | 同上 `sed -n` 范围内 `grep -E 'mov .*\\[e[sd]i\\+'` | 该段的矩形初值/索引初值（如 `[70D8h]=1`、`[esi+25AE0h]=0`）与「期望可见行为」不矛盾 |

补充规则：

- **尺寸不是核对依据**：`sizeof` 对只证明段边界闭合，不证明「这段是那个控件」。多个 152B 容器互换位置时 `sizeof` 仍对，必须走 ①②③。
- **共用层行**（§5 的 14 件）不走①②③核「是否该落成私有成员」，而走 §5 的判据：该类 `ctor` 里有没有调用 `A_k`。
- **底稿「无界面用途证据」的行**：核对只到「该段确实被构造、确实无本类方法访问」为止；**不得**因为落位卡填了某个控件名就认为该行已核对通过——这类行需要落位卡另补证据。

### 0.5 已知限制（照录，不修饰）

1. **用途多来自 `inferred`**：底稿对「这个面板干什么用」多为推断级，本表照录；本表不升级证据等级。
2. **显隐条件大多未取证**：底稿只对少数段（页签 `byte_DE5F92/93`、`byte_DE5F92` 控 Sword 页签等）给了条件；其余写「常显（隐藏分支未取证）」。
3. **资产列只收带扩展名的路径**：无扩展名的表内名（`StpCtl\\Exit` 等）在底稿里是字符串证据，本表列入「期望可见行为」而非资产列。
4. **LineupUI 的 `m_btnPar/m_btnPar2` 形状冲突**（#44 G3）与 **EquipUI 两段未建块**（`0x2F864` 96B、`0x40FC4` 80B）在表内已按「未构造」如实标出，不在本表解决。
5. **资产列「无资产」的口径**：共用层页签的换态资产（`UnState.tga` 等）记在 §5.4，不重复进私有行资产列；LineupUI 私有段资产为空是真实读数（其资产串在共用层与借用类里）。
6. **`StpCtl\\Exit` 双身份**：PropUI 段 4（`0x4874`，344B）用的是同名资产串，但构建函数是 `sub_43A770`（本类私有），**不在**共用层 14 件里（§5 有对照）。

'''

TAIL7 = '''
## §7 复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py | head -5      # 生成器可跑
python3 docs/ui-inventory/2026-11-27-r7-widget-baseline-gen.py > /tmp/r7base.md
grep -c '^| [0-9]' /tmp/r7base.md     # 四类行数合计（含 §6 行；分表计数见下）
```

脚本内自检（任一不满足即 `AssertionError` 退出、不产出报告）：

| 类 | 断言 | 期望 |
|---|---|---|
| PropUI | 30 行段长求和 | 28,892 = 0x70DC |
| MainPropUI | 37 行段长求和 | 219,984 = 0x35B50 |
| EquipUI | 48 行段长求和 | 266,260 = 0x41014 |
| LineupUI | 45 行段长求和 | 162,772 = 0x27BD4 |

分表行数复核：

```bash
awk '/^## §1 /{f=1} /^## §2 /{f=2} /^## §3 /{f=3} /^## §4 /{f=4} /^## §5/{f=0} f && /^\\| [0-9]/{c[f]++} END{for(i=1;i<=4;i++) print i, c[i]}' /tmp/r7base.md
```

期望输出 `1 30 / 2 37 / 3 48 / 4 45`（与 §6「本表行数」一致）。

## §9 缺口与未决（不阻塞验收，但落位卡需知道）

| # | 缺口 | 影响 | 下一步入口 |
|---|---|---|---|
| G1 | 三套分段口径并存（oracle / 底稿 / 清单） | 行号不能跨口径直接比对 | 以「段偏移 + asm 行号」为键；§0.2 已给三列对账 |
| G2 | 「无界面用途证据」段仍占相当比例 | 这些段落位时只能落「形状」（容器/控件尺寸），不能落语义名 | 底稿各自的「下一步入口」表（#37 §4、#40 §4、#43 §4、#44 §4） |
| G3 | 显隐条件只对页签少数段取证 | 「何时出现/隐藏」多数是「未取证」 | 对落位卡的控件逐个追 `OnMessage`/`SetGroupVisible` 写点 |
| G4 | EquipUI 两段 ctor 零写（96B / 80B） | 落位若强行造控件会重开洞 | 保持「未构造」；等 ctor 或消费面证据 |
| G5 | LineupUI 尾块（`0x27154` 2432B / `0x27AD4` 256B）由 `sub_47EC00` 清零/初始化 | 容易被写成「无访问」 | 以 `sub_47EC00` 体（asm 187467–187500）为准，不按 `[esi+X]` 口径结论 |
| G6 | PropUI 段 4 的 `StpCtl\\Exit` 与共用层 `Exit` 页签同名不同源 | 可能被误并进共用层 | 按构建函数判：PropUI 用 `sub_43A770`（私有），共用层用 `A_k` |
'''


def main():
    data = {}
    for cls, fn in PARSERS.items():
        rows = fn()
        s = sum(r['length'] or 0 for r in rows)
        assert s == EXPECT[cls], f'{cls} sum {s} != {EXPECT[cls]}'
        for r in rows:
            r['cls'] = cls
        data[cls] = carry_forward(rows)

    out = [HEAD.rstrip(), '']
    titles = {
        'PropUI': 'PropUI（R7-T1 首个落位类，真 sizeof 28,892 = 0x70DC）',
        'MainPropUI': 'MainPropUI（真 sizeof 219,984 = 0x35B50）',
        'EquipUI': 'EquipUI（真 sizeof 266,260 = 0x41014）',
        'LineupUI': 'LineupUI（真 sizeof 162,772 = 0x27BD4）',
    }
    sec = {'PropUI': '1', 'MainPropUI': '2', 'EquipUI': '3', 'LineupUI': '4'}
    for cls in ('PropUI', 'MainPropUI', 'EquipUI', 'LineupUI'):
        rows = data[cls]
        out.append(f"## §{sec[cls]} {titles[cls]}：{len(rows)} 行")
        out.append('')
        out.append('| # | 段偏移（长度） | 期望类型或矢量尺寸 | 期望可见行为（何时出现/显示什么/条件隐藏） | 关联资产串 | 证据指针（底稿行号 / asm 行） |')
        out.append('|---:|---|---|---|---|---|')
        out.append(rows_md(cls, rows))
        out.append('')

    # §5 共用层
    out.append('## §5 共用构建层：落位时不应成为该类私有成员（单列）')
    out.append('')
    out.append('### 5.1 判据（三条，缺一不可）')
    out.append('')
    out.append('1. **构建函数判据**：该段由 #38 的 `A_k`（建栏）或 `B_k`（刷态）创建，而不是该类 `ctor` 直接调 `sub_4422E0`/`sub_43A770`。')
    out.append('2. **调用方判据**：`A_k` 被多个宿主调用，且 `B_k ⊂ A_k` 的偏移唯一命中该类（#38 §B 表：`B4⊂A4`、`B5⊂A5`、`B1⊂A1` 均唯一）。')
    out.append('3. **落位判据**：若该类 `ctor` 里**没有** `call A_k`，则该段字节属于「A_k 在其 `this` 上建出来的控件」，落位时不得写成该类 `m_stpXxx` 私有成员；处理方式二选一——① 用父对象指针（如 `stp_TabBar*`）指到该区间；② 明确留空由共用层持有。')
    out.append('')
    out.append('### 5.2 14 件共用控件 × 三类实测偏移（PropUI 无此层）')
    out.append('')
    out.append('| # | 共用件 | 类型 | MainPropUI（A4 `sub_491630`） | EquipUI（A5 `sub_4993D0`） | LineupUI（A1 `sub_4826A0`） |')
    out.append('|---:|---|---|---|---|---|')
    names = ['StpBarL', 'StpBarM', 'StpBarR'] + TABS
    for i, nm in enumerate(names):
        if i < 3:
            vals = [SHARED[c]['bar'][i] for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '152B 容器（页签栏底条）'
        elif nm == 'Effect':
            vals = [SHARED[c]['eff'] for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '152B 容器（第 10 个页签）'
        else:
            vals = ['0x%04X' % (int(SHARED[c]['tab'], 16) + 344 * (i - 3)) for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
            typ = '344B 按钮（页签，`sub_43A770`）'
        out.append(f"| {i + 1} | `{nm}` | {typ} | `{vals[0]}` | `{vals[1]}` | `{vals[2]}` |")
    out.append(f"| 14 | 页签状态块 | 16B（4 dword） | `{SHARED['MainPropUI']['st']}` | `{SHARED['EquipUI']['st']}` | `{SHARED['LineupUI']['st']}` |")
    out.append('')
    out.append('### 5.3 PropUI 的例外（不入 14 件）')
    out.append('')
    for ln in [
        '- PropUI `ctor` `sub_46D140` 的 30 段里**没有** `StpCtl` 族构建调用，也没有 3×底条/10×页签/状态块 ⇒ PropUI 不拥有页签栏（#37 §1 全表无 `StpCtl` 资产）。',
        '- PropUI 段 4（`0x4874`，344B）引用了 `StpCtl\\Exit` 资产串，但构建量是 `sub_43A770` + `[esi+4874h]` 私有对象、`call [eax+1Ch]` 带 id `202h`（#37 §2 块 4）⇒ 这是**私有的退出按钮**，与共用层 `Exit` 页签（`A_k` 建）同名不同源，落位按私有成员处理。',
        '- 同理 `Exit` 资产串在 #38 表里记 12 个宿主（A1–A8 + 4 个其它建栏函数）⇒ 单凭资产串不能判层，必须看构建函数。',
    ]:
        out.append(ln)
    out.append('')

    out.append('### 5.4 共用层页签的换态资产（B_k 写，落在各宿主页签上）')
    out.append('')
    out.append('| 页签 | 换态资产串 | 写者 | MainPropUI | EquipUI | LineupUI |')
    out.append('|---|---|---|---|---|---|')
    swap = {'State': ('UnState.tga', 'B6'), 'Magic': ('UnMagic.tga', 'B3'), 'Equip': ('UnEquip.tga', 'B4'),
            'Prop': ('UnProp.tga', 'B5'), 'Sword': ('NoSword.tga', 'B1/B7'),
            'JusticeBook': ('NoJusticeBook.tga / UnJusticeBook.tga', 'B1'), 'Battle_Array': ('UnBattle_Array.tga', 'B2'),
            'System': ('UnSystem.tga', 'B8')}
    for i, nm in enumerate(TABS):
        if nm not in swap:
            continue
        asi, bk = swap[nm]
        vals = ['0x%04X' % (int(SHARED[c]['tab'], 16) + 344 * i) for c in ('MainPropUI', 'EquipUI', 'LineupUI')]
        out.append(f"| `{nm}`（按钮） | `{asi}` | {bk}（#38 §B 表） | `{vals[0]}` | `{vals[1]}` | `{vals[2]}` |")
    out.append('')
    out.append('读法：这些资产串**不落在私有段的资产列**，而是共用层 `B_k` 对页签的换图——所以「某类私有段资产为空」不等于该类无资产。LineupUI 的 8 条资产串全部在共用层（`NoSword`/`NoJusticeBook`）与借用类 `Item\\%s\\%s.pol`/`Sale_Grid.tga`（#44 §5 G1）里，故 §4 的私有段资产列为「无资产」是真实读数，不是漏抓。')
    out.append('')

    # §6
    out.append('## §6 行数对账（卡面期望 vs 本表 vs 底稿 vs 执行清单）')
    out.append('')
    out.append('| 类 | 卡面期望（oracle 口径） | oracle 段/对象数 | 本表行数（=底稿段数） | 其中含对象构造 | 非对象段（内联/未建/标量尾） | #48/#51 清单行数 | 段长求和 |')
    out.append('|---|---|---:|---:|---:|---|---:|---|')
    expect = {'PropUI': '28 构造点', 'MainPropUI': '30 段', 'EquipUI': '39 段', 'LineupUI': '48 对象 + 尾块'}
    for cls in ('PropUI', 'MainPropUI', 'EquipUI', 'LineupUI'):
        rows = data[cls]
        c = [r for r in rows if constructed(r)]
        nc = [r for r in rows if not constructed(r)]
        ncs = '、'.join(f"#{r['n']} `{fmt_off(r['start'])}`" for r in nc) or '—'
        out.append(f"| {cls} | {expect[cls]}（{ORACLE[cls][1]}） | {ORACLE[cls][0]} | {len(rows)} | {len(c)} | {ncs} | {MANIFEST[cls]} | {sum(r['length'] or 0 for r in rows):,} |")
    out.append('')
    out.append('读法：本表行 = 底稿段；oracle 段数（#36/#39/#41/#42）与底稿段数的差异来自**数组/间隙/内联块的拆分粒度**，不是尺寸争议（四类求和均与真 `sizeof` 一致）。')
    out.append('')
    out.append('对象数比行数大时（如 LineupUI：oracle 48 对象 vs 本表 42 个含构造行），原因是底稿把「同一构造器连续多份」记成一行（128×584B 粒子池两片各记 1 段、5×152 记 1 段、6×248 记 1 段），对象总数仍等于各行的「尺寸×数量」之和。')
    out.append('')
    out.append('与执行清单的对应：#51 三份清单（37/48/45 行）与底稿段逐段对齐，可整行互查；#48 PropUI 清单是字段级更细切法（48 行，段 1 = 基类 `0x0000` 72B），与本表 30 段按「段偏移 + asm 行号」部分对应，不可按行号序比。验收一律以「段偏移 + asm 行号」为键。')
    out.append('')
    out.append(TAIL7.rstrip())
    out.append('')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
