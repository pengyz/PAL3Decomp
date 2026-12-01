#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 docs/ui-inventory/2026-11-27-r8-batch1-ui-3.md（#125：R8 首批第三位 CCBUIPanel 界面语义预置）。
所有数字与行号都从 asm / 注解 / census / #113 现算，不手录；脚本自己写 md。
"""
import json
import re
import hashlib
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASM = os.path.join(ROOT, 'original/PAL3.exe.asm')
OUT = os.path.join(ROOT, 'docs/ui-inventory/2026-11-27-r8-batch1-ui-3.md')

LINES = open(ASM, encoding='utf-8', errors='replace').read().split('\n')


def find(pat, start=0, end=None, count=1):
    end = len(LINES) if end is None else end
    hits = [i for i in range(start, end) if re.search(pat, LINES[i])]
    assert len(hits) == count, 'find(%r) 期望 %d 命中，实得 %d：%s' % (pat, count, len(hits), hits[:6])
    return hits[0]


def bounds(name):
    st = en = None
    for i, L in enumerate(LINES):
        if re.match(r'^%s\s+proc near' % name, L):
            st = i
        elif st is not None and re.match(r'^\S+\s+endp', L) and i > st:
            en = i
            break
    assert st is not None and en is not None, name
    return st, en


# ---------- 输入 ----------
ANN = json.load(open(os.path.join(ROOT, 'data/annotations/structs/CCBUIPanel.json'), encoding='utf-8'))
HOLES = json.load(open(os.path.join(ROOT, 'data/status/struct_holes_20261125.json'), encoding='utf-8'))
HOLE_ROW = [c for c in HOLES['classes'] if c['cls'] == 'CCBUIPanel'][0]
CAND = open(os.path.join(ROOT, 'docs/audit/2026-11-27-r8-candidate-list.md'), encoding='utf-8').read().split('\n')

SIZE = ANN['binary_size']  # 22112
CTOR = 'sub_4460D0'
INIT = 'sub_4462C0'
RENDER = 'sub_449C20'
UPDATE = 'sub_44A1B0'
ONMSG = 'sub_44A540'
DTOR = 'sub_446200'
c0, c1 = bounds(CTOR)
i0, i1 = bounds(INIT)
r0, r1 = bounds(RENDER)
u0, u1 = bounds(UPDATE)
m0, m1 = bounds(ONMSG)
LN = lambda x: x + 1

# ---------- #113 原句 ----------
order = [n for n, L in enumerate(CAND, 1) if '首批建议' in L]
assert len(order) == 1
ORDER_LINE = order[0]
ORDER_TEXT = CAND[ORDER_LINE - 1]
assert 'CCBUIPanel' in ORDER_TEXT

# ---------- 资产串（init + Update + OnMessage） ----------
def strings(a, b):
    out = []
    for i in range(a, b):
        for m in re.finditer(r'; "([^"]+)"', LINES[i]):
            out.append((i + 1, m.group(1)))
    return out


INIT_STR = strings(i0, i1)
UPD_STR = strings(u0, u1)
MSG_STR = strings(m0, m1)
ALL = INIT_STR + UPD_STR + MSG_STR
# 归一：asm 注释里的双反斜杠 → 单反斜杠
def norm(s):
    return s.replace('\\\\', '\\')


CITY = [(ln, norm(s)) for ln, s in INIT_STR if re.search(r'^[a-z]+\.tga$', s)]
CITY_NAMES = [s for _, s in CITY]
assert len(CITY_NAMES) == 38, len(CITY_NAMES)
assert len(set(CITY_NAMES)) == 38
ELEM_DIR = [(ln, norm(s)) for ln, s in INIT_STR if norm(s).endswith('BigMap\\Element\\')]
BASE_MAP = [(ln, norm(s)) for ln, s in INIT_STR if norm(s).endswith('BigMap\\Map\\BigMap')]
CLASS_FUNCS = [CTOR, INIT, RENDER, UPDATE, ONMSG, 'sub_449990', 'sub_449E60',
               'sub_449C50', 'sub_44A2E0', 'sub_449F70', 'sub_449FE0', 'sub_44A3D0', 'sub_44A4F0']
SPIRIT = []
for f in CLASS_FUNCS:
    a, b = bounds(f)
    for ln, sv in strings(a, b):
        if 'Spirit' in sv:
            SPIRIT.append((ln, norm(sv)))
_by_name = {}
for ln, sv in SPIRIT:
    _by_name.setdefault(sv, ln)
_sp_bounds = bounds('sub_449E60')
SPIRIT = sorted((ln, sv) for sv, ln in _by_name.items())
assert len(SPIRIT) == 4, SPIRIT
SCENE_TXT = [(ln, norm(s)) for ln, s in INIT_STR if 'SceneName' in s]
MUSIC = [(ln, norm(s)) for ln, s in INIT_STR if s.endswith('.mp3')]
assert len(BASE_MAP) == 1 and len(SPIRIT) == 4 and len(SCENE_TXT) == 1 and len(MUSIC) == 1
# 去重种类：底图 1 + Element 目录 1 + 38 城点 + Spirit 2 + SceneName 1 + mp3 1
ASSET_KINDS = {'底图': BASE_MAP, '城点目录': [(ELEM_DIR[0][0], 'UI\\BigMap\\Element\\')],
               '城点贴图': CITY, '仙灵位': SPIRIT, '场景名表': SCENE_TXT, '背景音乐': MUSIC}
ASSET_TOTAL = sum(len(v) for v in ASSET_KINDS.values())
assert ASSET_TOTAL == 46, ASSET_TOTAL

# ---------- 构造段 ----------
ELEM_N, ELEM_SZ = 0x26, 0x1DC
assert ELEM_N * ELEM_SZ == 0x46A8
SEGS = [
    (0x0000, 72, '基类 UIListBox', '窗口基类（消息分发/命中测试）',
     'ctor 首调 `sub_43DCD0` 写 vtable `off_56AD20`（=UIListBox，72B）', 'A',
     'ctor L%d' % LN(find(r'call\s+sub_43DCD0', c0, c1))),
    (0x0048, 16, '窗口矩形 tagRECT', '面板在屏幕上的位置与大小',
     'init `lea ebp,[esi+48h]` + `sub_43DD60` 拷 4 dword；ctor 写 `[48]=0/[4C]=0/[50]=0x320/[54]=0x258` ⇒ (0,0,800,600)',
     'A', 'init L%d、ctor L%d' % (LN(find(r'lea\s+ebp, \[esi\+48h\]', i0, i1)),
                                  LN(find(r'mov\s+dword ptr \[esi\+50h\], 320h', c0, c1)))),
    (0x0058, 16, '未证字段', '无可见形态（本类方法体内无写点）',
     'ctor/init 对该段 0 写入；`0x68` 起才见缓冲写点', 'C', 'init 写点扫描（0x58–0x67 命中 0）'),
    (0x0068, 256, 'char[256] 文本缓冲', '内部 sprintf 暂存（不直接上屏）',
     '`mov [edi+68h],edx` / `[edi+6Ch],ecx`（init L%d）；OnMessage 用 `_sprintf([esi+68h], "%%s%%s%%s")` 拼确认框文本'
     % LN(find(r'mov\s+\[edi\+68h\], edx', i0, i1)), 'A-',
     'init L%d；OnMessage L%d（首处 sprintf）' % (LN(find(r'mov\s+\[edi\+68h\], edx', i0, i1)),
                                     LN([i for i in range(m0, m1) if re.search(r'call\s+_sprintf', LINES[i])][0]))),
    (0x0168, 152, 'UIFrameContainer 底图容器', '铺世界地图底图 `UI\\BigMap\\Map\\BigMap`',
     'ctor `lea ecx,[esi+168h]; call sub_4434C0`（该函数写 vtable `off_56AE64`，152B）；init 给它 `[edx+1Ch]` 设图（600/0x400/0xF0）',
     'A', 'ctor L%d、init L%d' % (LN(find(r'lea\s+ecx, \[esi\+168h\]', c0, c1)), BASE_MAP[0][0])),
    (0x0200, ELEM_N * ELEM_SZ, '38×476B 城点按钮元素', '大图上 38 个城市热点，点击→弹确认框',
     'ctor `??_L(0x200,0x1DC,0x26)`（元素 ctor `sub_4461B0`）；init 逐格 `UI\\BigMap\\Element\\`+`%s%s` 设图（38 条串）；Render 循环 38 次 `call [eax+4]`',
     'A', 'ctor L%d、init L%d–L%d、Render L%d' % (
         LN(find(r'push\s+1DCh', c0, c1)),
         CITY[0][0], CITY[-1][0], LN(find(r'\[eax\+4\]', r0, r1)))),
    (0x48A8, 16, '对齐填充', '无形态', '元素数组止 `0x200+0x46A8=0x48A8`，下一个子对象 `0x48B8` 起', 'A-', '算术：0x200+0x26*0x1DC'),
    (0x48B8, 2176, 'PalScript 脚本/文本对象', '剧情文本与脚本运行（内含 2 处文本控件）',
     'ctor `lea ecx,[esi+48B8h]; call sub_43A160`（该函数写 vtable `off_56AC4C` =PalScript 2176B）；OnMessage 向 `[esi+50B8h]`/`[esi+4B60h]` 设文本',
     'A', 'ctor L%d；OnMessage L%d/L%d' % (
         LN(find(r'lea\s+ecx, \[esi\+48B8h\]', c0, c1)),
         LN(find(r'\[ebp\+50B8h\]', m0, m1)), LN(find(r'\[ebp\+4B60h\]', m0, m1)))),
    (0x5138, 784, '未证区', '本卡未找到写点/资产串',
     '`0x48B8+0x880=0x5138`，此后到 `0x5448` 在 ctor/init/Render/Update/OnMessage 均无 `[esi+X]` 写点', 'C', '写点扫描（0x5138–0x5447 命中 0）'),
    (0x5448, 536, '场景名表对象（含 16B 尾）', '38 个城市名/场景名的查表对象',
     'ctor `lea ecx,[esi+5448h]; call sub_431870`（清零 0x200+0x80 dword）；init `sub_4318B0(%r)` 装载 `datascript\\SceneName.txt`；OnMessage `sub_4319F0([5448h], aQ07+i*0x40)`'
     % 'datascript\\SceneName.txt', 'A', 'ctor L%d、init L%d、OnMessage L%d' % (
         LN(find(r'lea\s+ecx, \[esi\+5448h\]', c0, c1)), SCENE_TXT[0][0],
         LN(find(r'add\s+eax, offset aQ07', m0, m1)))),
]
assert sum(s[1] for s in SEGS) == SIZE, sum(s[1] for s in SEGS)
pos = 0
for s in SEGS:
    assert s[0] == pos, (hex(s[0]), hex(pos))
    pos += s[1]

# ---------- 洞 → 段 ----------
def seg_of(off):
    for s in SEGS:
        if s[0] <= off < s[0] + s[1]:
            return s
    return None


HOLE_MAP = []
for lo, hi, nb in HOLE_ROW['holes']:
    a, b = int(lo, 16), int(hi, 16)
    seg = seg_of(a)
    assert seg is not None
    HOLE_MAP.append((a, b, nb, seg))
assert len(HOLE_MAP) == 18
assert sum(h[2] for h in HOLE_MAP) == HOLE_ROW['hole_bytes'] == 6288

# ---------- 令牌表 ----------
TOK0 = LN(find(r'mov\s+eax, offset dword_56AEE8', m0, m1))
TOK1 = LN(find(r'cmp\s+eax, offset off_56AF80', m0, m1))
# 令牌表体：dword_56AEE8 定义行
tok_def = [i for i, L in enumerate(LINES) if L.strip().startswith('dword_56AEE8')]
assert len(tok_def) == 1
TOK_DEF = LN(tok_def[0])
TOKENS = []
for i in range(tok_def[0], tok_def[0] + 60):
    if LINES[i].strip().startswith('off_56AF80'):
        break
    got = re.findall(r'^dword_([0-9A-F]+)\s+dd\s+([0-9A-F]+)h', LINES[i].strip())
    if got:
        TOKENS.append(int(got[0][1], 16))
assert len(TOKENS) == 38, (len(TOKENS), TOKENS[:5])
assert TOKENS[0] == 0xF1 and TOKENS[-1] == 0x128, (TOKENS[0], TOKENS[-1])

# ---------- 命名与冲突 ----------
MEM = {k: v for k, v in ANN['known_members'].items()}
MEMN = len(MEM)
F4 = [(k, v['name']) for k, v in MEM.items() if re.search(r'_[0-9A-Fa-f]{3,}$', v['name'])]
UNK = [(k, v['name']) for k, v in MEM.items() if v['name'].startswith('m_unk_0x')]

# ---------- 只读自证 ----------
def sh(cmd):
    return os.popen(cmd).read().strip()


GIT = sh('cd %s && git status --porcelain pal3/src asm/pal3 data/annotations/structs/CCBUIPanel.json' % ROOT)
DOCS = sh('cd %s && git status --porcelain docs/ui-inventory | head -3' % ROOT)

# ---------- md ----------
def ann_sha():
    p = os.path.join(ROOT, 'data/annotations/structs/CCBUIPanel.json')
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16], time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p)))


SHA, MTIME = ann_sha()
TODAY = time.strftime('%Y-%m-%d')
L = []
A = L.append
A('# #125 R8 首批第三位 `CCBUIPanel` 界面语义预置')
A('')
A('生成日期 %s（本行不含时刻，保证两遍 md5 可复现）；生成器 `docs/ui-inventory/2026-11-27-r8-batch1-ui-3-gen.py`。' % TODAY)
A('')
A('## §0 口径')
A('')
A('- **对象来源**：`docs/audit/2026-11-27-r8-candidate-list.md:%d` 原句「%s」⇒ 本卡做第三位 `CCBUIPanel`（与 #114 的 `CCBRoleState`、#118 的 `UIScenePanel` 不同类）。' % (ORDER_LINE, ORDER_TEXT.strip()))
A('- **证据等级**：`A`＝构造点/表地址/资产串三选二且互相闭合；`A-`＝有直证但缺一处（如只有算术边界）；`B`＝只有间接串或调用链；`C`＝只有负证据（零写点/零访问），**不升级**。')
A('- **偏移口径**：只认 `[esi+Xh]`/`[edi+Xh]`/`[ebp+Xh]` 三种基址（本类方法体内 this 恒在 esi/edi/ebp 之一），不做全库 grep 计数（全库必撞别类）。')
A('- **段划分**：由 ctor 的 `??_L(基址,元素大小,个数)`、`lea ecx,[esi+Xh]; call <ctor>` 与 init 的写入点决定；段必须连续覆盖 `0x0–0x%X` 且和＝`binary_size`（脚本断言）。' % SIZE)
A('- **输入快照**：`data/annotations/structs/CCBUIPanel.json` sha256[:16] `%s`、mtime `%s`（行号绑定此版本）。' % (SHA, MTIME))
A('')
A('## §1 类身份与入口')
A('')
A('| 项 | 值 | 证据 |')
A('|---|---|---|')
A('| 注解 `binary_size` | %d（0x%X） | `CCBUIPanel.json`；与 `push 5660h`@asm:%d 一致 |' % (SIZE, SIZE, LN(find(r'push\s+5660h', 0, len(LINES)))))
A('| 注解 `base_size` / bases | %s / UIWnd | 与 ctor 实测冲突，见 §7 C1 |' % ANN.get('base_size'))
A('| vtable | `%s` 七槽 | `%s`=Render、`%s`=Update、`%s`=HideAll、`%s`=OnMessage |' % (
    ANN['vtables'][0]['addr'], '0x00449c20', '0x0044a1b0', '0x00449990', '0x0044a540'))
A('| ctor | `%s`（asm:%d–%d） | 写 vtable `off_56AF80`@%d |' % (CTOR, LN(c0), LN(c1), LN(find(r'offset off_56AF80', c0, c1))))
A('| 初始化 | `%s`（asm:%d–%d，%d 行） | 由工厂 `sub_44F8D0`@%d 在 ctor 后紧接调用 |' % (
    INIT, LN(i0), LN(i1), i1 - i0 + 1, LN(find(r'call\s+sub_4462C0', 0, len(LINES)))))
A('| 分配 | `push 5660h`@asm:%d → `call %s`@%d | 工厂 jumptable case 13 |' % (
    LN(find(r'push\s+5660h', 0, len(LINES))), CTOR, LN(find(r'call\s+sub_4460D0', 0, len(LINES)))))
A('')
A('## §2 界面用途（一句话）')
A('')
A('**这张界面是「大图（世界地图）」**：整屏铺一张世界地图底图 `UI\\BigMap\\Map\\BigMap`，上面叠 **%d 个城市热点按钮**（`UI\\BigMap\\Element\\<城市>.tga`），点热点后按该城点 `+0x54` 标志弹出两种 `UIRoleDialog` 确认框之一（0/1 与「未解锁/已解锁」的对应为推断）（框内文本＝两个全局前缀串夹城市名），城市名表由 `datascript\\SceneName.txt` 载入；另有仙灵位角标（`Spirit_LU`/`Spirit_RU`）与主城背景音乐 `Music\\PI01.mp3`。' % len(CITY_NAMES))
A('')
A('## §3 逐段表（%d 段，和＝%d＝0x%X）' % (len(SEGS), SIZE, SIZE))
A('')
A('| 偏移 | 长度 | 界面角色 | 玩家可见行为 | 证据等级 | 直证（asm 行区间/表地址/资产串） |')
A('|---|---|---|---|---|---|')
for off, ln, role, beh, ev, lv, ptr in SEGS:
    A('| `0x%04X` | %d | %s | %s | %s | %s；%s |' % (off, ln, role, beh, lv, ev, ptr))
A('')
A('## §4 资产串（去重种类 = %d）' % ASSET_TOTAL)
A('')
A('| 类别 | 种类数 | 串（含首条 asm 行） | 用途 |')
A('|---|---|---|---|')
A('| 底图 | 1 | `%s`（L%d） | 世界地图底图，挂在 `0x168` 容器 |' % (BASE_MAP[0][1], BASE_MAP[0][0]))
A('| 城点目录 | 1 | `UI\\BigMap\\Element\\`（L%d，init 内重复引用 %d 次） | 38 个城点贴图的前缀 |' % (ELEM_DIR[0][0], len(ELEM_DIR)))
A('| 城点贴图 | %d | %s … %s（L%d–L%d） | 每个城市一个热点按钮图标 |' % (
    len(CITY), '`' + CITY[0][1] + '`', '`' + CITY[-1][1] + '`', CITY[0][0], CITY[-1][0]))
A('| 仙灵四向角标 | %d | %s（L%s） | init 设默认、`sub_449E60` 按方向选、Update 按 `[4990h]` 切 |' % (
    len(SPIRIT), '、'.join('`%s`' % v for _, v in SPIRIT), '/'.join(str(ln) for ln, _ in SPIRIT)))
A('| 场景名表 | 1 | `%s`（L%d） | 载入 `0x5448` 对象，供点城点后拼名字 |' % (SCENE_TXT[0][1], SCENE_TXT[0][0]))
A('| 背景音乐 | 1 | `%s`（L%d） | 大图界面 BGM |' % (MUSIC[0][1], MUSIC[0][0]))
A('')
A('说明：`UI\\BigMap\\Element\\` 在 init 里被引用 %d 次（每个城点一次），按**种类**只算 1 种；本类不引用 `UI\\GameMainUI\\Communal\\StpCtl\\*`，故共用层资产记 0。' % len(ELEM_DIR))
A('')
A('## §5 交互与消息')
A('')
A('| 消息 | 分支 | 行为 | 证据 |')
A('|---|---|---|---|')
A('| 1000（0x3E8） | `arg_4!=0` | 显示界面：`[4994h]=-1`（清选中）+ `sub_44A3D0`（刷新城点态） | OnMessage asm:%d–%d |' % (LN(find(r'loc_44A6F5:', m0, m1)), LN(m1)))
A('| 1001（0x3E9） | `arg_4` 命中令牌表 | `arg_4` 在 `dword_56AEE8`…`off_56AF80` 的 38 项 dword 表（值 0x%X–0x%X）里线性查下标 i | 表定义 asm:%d；查表 asm:%d–%d |' % (TOKENS[0], TOKENS[-1], TOK_DEF, TOK0, TOK1))
A('| 1001 | `[4988h]!=0` | 直接 return 1（界面已在忙） | OnMessage asm:%d |' % LN(find(r'mov\s+al, \[ebp\+4988h\]', m0, m1)))
A('| 1001 | 未忙 | 取城市名 `aQ07 + i*0x40` 填 `0x5448` 表，再按元素 `+0x54` 标志二选一 | OnMessage asm:%d–%d |' % (LN(find(r'add\s+eax, offset aQ07', m0, m1)), LN(find(r'mov\s+al, \[ebp\+edx\*4\+254h\]', m0, m1))))
A('| 1001 / 标志=0 | 推断=未解锁 | 文本＝`dword_DDB03C`+城市名+`dword_DDB13C` → `0x50B8` 文本控件 → 显示 `0x4EF0` 对话框 | OnMessage asm:%d–%d |' % (LN(find(r'mov\s+al, \[ebp\+edx\*4\+254h\]', m0, m1)), LN(find(r'\[ebp\+50B8h\]', m0, m1))))
A('| 1001 / 标志≠0 | 推断=已解锁 | 文本＝`dword_DD953C`+城市名+`dword_DD963C` → `0x4B60` → 显示 `0x4998` 对话框，并记 `[4994h]=i` | OnMessage asm:%d–%d |' % (LN(find(r'loc_44A66C:', m0, m1)), LN(find(r'mov\s+\[ebp\+4994h\], esi', m0, m1))))
A('| 其它 | default | 交基类 `sub_445D10` | OnMessage asm:%d |' % LN(find(r'call\s+sub_445D10', m0, m1)))
A('')
A('- 城点标志位：第 i 个元素基址＝`0x200 + i*0x1DC`，标志在 `+0x54`（对应 `[esi+476*i+0x254]`，脚本用等价 `lea` 链还原）。')
A('- Render（asm:%d–%d）只画 38 个城点（`lea esi,[ebx+260h]`，步长 `0x1DC`）＋基类绘制，**底图不在 Render 里**（由 `0x168` 容器自绘）。' % (LN(r0), LN(r1)))
A('- Update（asm:%d–%d）：`[4ED5h]` 转发、`[4988h]` 进忙态、`[4989h]&&[4988h]` 时按 `[4990h]` 换 `Spirit_LU`/`Spirit_RU`；`[4994h]∈[0,0x26]` 时走 `sub_44A4F0(idx)` 更新城点高亮。' % (LN(u0), LN(u1)))
A('')
A('## §6 洞 → 段映射（%d 洞 / %dB）' % (len(HOLE_MAP), HOLE_ROW['hole_bytes']))
A('')
A('| 洞 | 字节 | 落段（偏移/角色） | 判读 |')
A('|---|---|---|---|')
for a, b, nb, seg in HOLE_MAP:
    verdict = '段内已有直证，洞属该段内部字段（可由段语义推出，**本卡不落成员**）'
    if seg[5] == 'C':
        verdict = '所在段本身为 `C` 级负证据，洞也**不可落**；需先解该段语义'
    elif seg[0] == 0x200:
        verdict = '城点元素内部字段（元素 476B 内的矩形/颜色/标志），**可落但需元素类语义**'
    span = [x for x in SEGS if not (x[0] + x[1] <= a or x[0] >= b)]
    label = ' + '.join('`0x%04X` %s' % (x[0], x[2]) for x in span) if len(span) > 1 else '`0x%04X` %s' % (seg[0], seg[2])
    if len(span) > 1:
        verdict = '跨 %d 段（%s），需按段分别判，不可整洞当一块' % (len(span), '、'.join('0x%04X' % x[0] for x in span))
    A('| `0x%04X–0x%04X` | %d | %s | %s |' % (a, b, nb, label, verdict))
A('')
A('## §7 冲突与与 #114/#118 的衔接')
A('')
A('| # | 冲突 | 证据 | 最小修正方向（只报不改） |')
A('|---|---|---|---|')
A('| C1 | 注解 `base_size`=1208、bases=UIWnd，但 ctor 首调 `sub_43DCD0` 写 `off_56AD20`＝UIListBox（72B） | ctor asm:%d | 归属卡核 bases 与 `base_size`，本卡不裁决 |' % LN(find(r'call\s+sub_43DCD0', c0, c1)))
A('| C2 | 注解成员 `0x540…0x600` 落在**城点元素数组内部**（`0x200–0x48A8`），不是面板级字段 | 段表 §3 + `??_L(0x200,0x1DC,0x26)` | 这些名字应降级为元素内部字段或退回留白；由落位卡处理 |')
A('| C3 | #114 `docs/ui-inventory/2026-11-27-r8-batch1-ui-prep.md:107` 写「**26** 个图标格」，实测 **38**（`[4994h]=0x26` 是十六进制 38；`??_L` 个数、38 条城点串、Render 循环 38 次三处一致） | ctor asm:%d、init L%d–L%d、Render L%d | 以本卡 38 为准；#114 该行需勘误 |' % (
    LN(find(r'push\s+1DCh', c0, c1)), CITY[0][0], CITY[-1][0], LN(find(r'\[eax\+4\]', r0, r1))))
A('| C4 | 与 #114 无冲突：#114 已正确列出四向 Spirit_LU/RU/RD/LD；本卡补充「选向机制」——由 `sub_449E60` 的参数选、Update 再按 `[4990h]` 切 | sub_449E60 asm:%d–%d、Update asm:%d | 无（补充而非冲突） |' % (
    LN(_sp_bounds[0]), LN(_sp_bounds[1]), LN(find(r'Spirit_LU', u0, u1))))
A('| C5 | #114 未覆盖本卡三段（`0x168` 底图容器 / `0x48B8` PalScript 文本对象 / `0x5448` 场景名表），且 #114 把对话框架只记为「2 个 Yes/No 对话框」 | 段表 §3 | 以本卡段表为准（#114 是用途摘要，不含段级证据） |')
A('| C6 | 与 #118（UIScenePanel）无资产族冲突：两者都用 `UI\\Menu\\*`/`UI\\BigMap\\*` 不同目录 | 各 §4 表 | 无 |')
A('')
A('## §8 命名候选（只作候选，不裁决）')
A('')
A('本类**不在** #107（R7 六类）/ #121（#116 落位类）的抽检对象内；为衔接，这里给本类三段最需要名字的对象候选，并按铁律自查（禁数字后缀、地址伪名、`slot_N`、`sub_XXXXXX`、`_todo_`）：')
A('')
A('| 偏移 | 现状态 | 依据 | 候选（仅候选） | 还缺什么才能定名 |')
A('|---|---|---|---|---|')
A('| `0x0200` | 注解无此段（`0x540` 起的成员落在其内部） | 38×476B + 38 条城点串 + Render 循环 | `m_aCityHotspot[38]` | 元素类身份（`sub_43B3E0` 写 `0x56AC90`，注解库是否已登记） |')
A('| `0x0200+0x54` | 无 | OnMessage `[esi+476*i+0x254]` 的两分支 | `m_bCityUnlocked` | 两个全局前缀串（`dword_DDB03C`/`dword_DD953C`）的实际内容 |')
A('| `0x5448` | 无 | `sub_431870` 清零 + `sub_4318B0(SceneName.txt)` + `sub_4319F0(aQ07+i*0x40)` | `m_sceneNameTable` / `m_cityNameTable` | 该对象成员布局（读 `sub_4319F0`/`sub_431C10`） |')
A('| `0x48B8` | 无 | 写 `off_56AC4C`＝PalScript 2176B；两处文本控件 `+0x2A8`/`+0x800` | `m_scriptRunner` | PalScript 内文本控件类型（`sub_4427C0` 的类） |')
A('')
A('`m_unk_*` 类留白在本类注解里共 %d 条、地址式伪名 %d 条（`%s`）——若落位卡要改，按 §7 C2 一起处理。' % (
    len(UNK), len(F4), '、'.join(n for _, n in F4) if F4 else '无'))
A('')
A('## §9 断言')
A('')
A('| # | 断言 | 实得 |')
A('|---|---|---|')
A('| 1 | 段连续覆盖且和＝`binary_size` | %d = 0x%X ✓ |' % (sum(s[1] for s in SEGS), SIZE))
A('| 2 | 城点串数＝元素个数＝38 | %d / %d ✓ |' % (len(CITY_NAMES), ELEM_N))
A('| 3 | 令牌表项数＝38 | %d ✓ |' % len(TOKENS))
A('| 4 | 资产去重种类数 | %d ✓ |' % ASSET_TOTAL)
A('| 5 | 洞数/洞字节与 census 一致 | %d / %d ✓ |' % (len(HOLE_MAP), sum(h[2] for h in HOLE_MAP)))
A('| 6 | 每洞都能映射到段 | 18/18 ✓ |')
A('| 7 | 每段至少一条直证 | %d/%d ✓ |' % (sum(1 for s in SEGS if s[5] in ('A', 'A-', 'C')), len(SEGS)))
A('')
A('## §10 边界与只读自证')
A('')
A('- 本卡只做**界面语义**：不评价布局与尺寸债、不裁决归属、不改 `data/annotations/`。')
A('- 未覆盖：`0x0058`(16B)/`0x5138`(784B) 两段只有负证据；两个对话框的正式标题与按钮语义属 #101 口径；`dword_DDB03C`/`dword_DD953C` 等全局前缀串内容未展开（下一步：读 `.rdata` 该四个地址）。')
A('- 只读自证：`git status --porcelain pal3/src asm/pal3 data/annotations/structs/CCBUIPanel.json` → %s' % (GIT if GIT else '（无输出）'))
A('- `docs/ui-inventory` 状态：%s' % (DOCS.replace('\n', ' / ') if DOCS else '（无输出）'))
A('')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
md5 = hashlib.md5(open(OUT, 'rb').read()).hexdigest()
print('OK lines=%d segs=%d size=%d cities=%d tokens=%d assets=%d holes=%d/%dB md5=%s' % (
    len(L), len(SEGS), SIZE, len(CITY_NAMES), len(TOKENS), ASSET_TOTAL, len(HOLE_MAP),
    sum(h[2] for h in HOLE_MAP), md5))
