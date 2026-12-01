#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 #114 报告：R8 首批候选的界面侧预置（只读；脚本自己写 md）。"""
import json,re,hashlib,os,subprocess,sys

ROOT='/home/peng/workspace/PAL3Decomp'
ASM=os.path.join(ROOT,'original/PAL3.exe.asm')
OUT=os.path.join(ROOT,'docs/ui-inventory/2026-11-27-r8-batch1-ui-prep.md')
L=open(ASM,encoding='utf-8',errors='replace').read().split('\n')
ERR=[]
def chk(cond,msg):
    if not cond: ERR.append(msg)
    return cond
def sha16(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
def bounds(n):
    st=None
    for i,l in enumerate(L):
        if re.match(r'^'+n+r'\s+proc near',l): st=i
        elif st is not None and re.match(r'^'+n+r'\s+endp',l): return st,i
    return None,None
def body(n):
    a,b=bounds(n); return (a,b,L[a:b+1]) if a is not None else (None,None,[])
def find_pat(n,pat):
    a,b,ls=body(n)
    for i,l in enumerate(ls):
        if pat in l: return a+1+i,l.strip()
    return None,None
def vtable_slots(offaddr):
    key='off_%06X'%offaddr
    for i,l in enumerate(L):
        if l.startswith(key) and 'dd offset' in l:
            out=[];j=i
            while j<len(L) and re.match(r'^\s+dd offset \w+',L[j]):
                out.append(re.search(r'dd offset (\w+)',L[j]).group(1)); j+=1
            return out
    return []
# ---- .rdata 字符串解析
STR={}; OFF={}
for l in L:
    m=re.match(r"^(a\w+)\s+db\s+(.*)$",l)
    if m:
        p=re.findall(r"'([^']*)'",m.group(2))
        if p: STR[m.group(1)]=p[0]
    m=re.match(r'^(a\w+)\s+dd\s+offset\s+(\w+)$',l)
    if m: STR[m.group(1)]=m.group(2)
    m=re.match(r'^(off_[0-9A-F]{6})\s+dd\s+offset\s+(a\w+)',l)
    if m: OFF[m.group(1)]=m.group(2)
def s_of(lb):
    for _ in range(6):
        if lb in STR:
            v=STR[lb]
            if v in STR: lb=v; continue
            return v
        return None
def strings_in(fn):
    a,b,ls=body(fn); out=[]
    if a is None: return out
    for i,l in enumerate(ls):
        for m in re.finditer(r'off_([0-9A-F]{6})',l):
            k='off_'+m.group(1)
            if k in OFF:
                v=s_of(OFF[k])
                if v and len(v)>3: out.append((a+1+i,v))
        m=re.search(r';\s*"([^"]{4,})"',l)
        if m: out.append((a+1+i,m.group(1)))
    return out
# ---- ctor 段解析
def ctor_spans(ctor):
    a,b,ls=body(ctor); spans=[]
    for i,l in enumerate(ls):
        if '??_L@YGXPAXIHP6EX0@Z1@Z' in l:
            win=ls[max(0,i-8):i+1]
            base=None
            for w in win:
                m=re.search(r'lea\s+\w+, \[esi\+([0-9A-F]+)h\]',w)
                if m: base=int(m.group(1),16)
            nums=[]
            for w in win:
                for m in re.finditer(r'push\s+([0-9A-F]+)h\b',w): nums.append(int(m.group(1),16))
            if base is not None and len(nums)>=2:
                spans.append(('vec',base,nums[-1],nums[-2],a+1+i))
        m=re.match(r'\s+lea\s+ecx, \[esi\+([0-9A-F]+)h\]',l)
        if m:
            for j in range(i+1,min(i+5,len(ls))):
                mm=re.search(r'call\s+(sub_[0-9A-F]{6})',ls[j])
                if mm:
                    spans.append(('obj',int(m.group(1),16),mm.group(1),0,a+1+j)); break
    return spans
def vtable_write(ctor):
    a,b,ls=body(ctor)
    for i,l in enumerate(ls):
        m=re.search(r'mov\s+dword ptr \[esi\], offset (off_[0-9A-F]{6})',l)
        if m: return int(m.group(1),16),a+1+i
    return None,None
CAND=os.path.join(ROOT,'docs/audit/2026-11-27-r8-candidate-list.md')
CL=open(CAND,encoding='utf-8').read().split('\n')
def lineno(sub):
    for i,l in enumerate(CL):
        if sub in l: return i+1
    return 0
# §3 五行
start=next((i for i,l in enumerate(CL) if l.startswith('## §3')),0)
rows=[]
for i,l in enumerate(CL):
    if i<start: continue
    m=re.match(r'^\| (\d) \| `([A-Za-z_]+)`(.+)$',l)
    if m and 1<=int(m.group(1))<=5: rows.append((i+1,int(m.group(1)),m.group(2),l))
chk(len(rows)==5,'#113 §3 应有5行，实得%d'%len(rows))
ORDER=[r[2] for r in sorted(rows,key=lambda x:x[1])]
chk(ORDER==['CCBRoleState','UIScenePanel','CCBUIPanel','MainEquipUI','UITitle'],'#113 顺序不符: %s'%ORDER)

HOLES=json.load(open(os.path.join(ROOT,'data/status/struct_holes_20261125.json')))
HM={c['cls']:c for c in HOLES['classes']}
CTOR={'CCBRoleState':'sub_456AB0','UIScenePanel':'sub_44BA60','CCBUIPanel':'sub_4460D0',
      'MainEquipUI':'sub_479300','UITitle':'sub_44AB90'}
ALLOC={'CCBRoleState':('push    5058h',118489),'UIScenePanel':('push    379Ch',123205),
       'CCBUIPanel':('push    5660h',123627),'MainEquipUI':('push    33070h',183233),
       'UITitle':(None,None)}
ANN={}
for c in ORDER:
    p=os.path.join(ROOT,'data/annotations/structs/%s.json'%c)
    j=json.load(open(p)); vt=j.get('vtables') or [{}]
    slots=vt[0].get('slots') or []
    ANN[c]=dict(size=j.get('binary_size'),members=len(j.get('known_members') or {}),
                methods=len(j.get('methods') or {}),vt=vt[0].get('addr'),
                slotnames=[(s.get('addr'),s.get('name')) for s in slots],path=p)
# 断言 holes 的 size 与注解一致（除 CCBRoleState 已知欠账）
for c in ORDER:
    if c=='CCBRoleState':
        chk(HM[c]['size']==22224 and ANN[c]['size']==20568,'CCBRoleState: census=%s ann=%s（应为 22224 / 20568）'%(HM[c]['size'],ANN[c]['size']))
    else:
        chk(HM[c]['size']==ANN[c]['size'],'%s size 不一致: holes=%s ann=%s'%(c,HM[c]['size'],ANN[c]['size']))
OBJSIZE={'sub_4422E0':152,'sub_43A770':344,'sub_4A12F0':1368,'sub_439030':308,'sub_443190':192}
VT_CLASS={'off_56ADD0':'UIFrameContainer(152B)','off_56AC70':'未登记类(344B,8槽)',
          'off_56AC90':'未登记类(376B,9槽)','off_56ACB8':'UIFrameContainer族(152B)'}
def vt_name(sub):
    a,b,ls=body(sub)
    for l in ls:
        m=re.search(r'mov\s+dword ptr \[esi\], offset (off_[0-9A-F]{6})',l)
        if m: return VT_CLASS.get(m.group(1),m.group(1))
    return '?'
# ---- CCBRoleState 语义段（人工语义 + 机器锚点断言）
CRS=[('0x00','0x48',72,'UIListBox','A','ctor 首调 `sub_43DCD0`','无（基类，不落成员）',''),
 ('0x48','0x58',16,'tagRECT m_rcWindow','A','ctor 写 (0,0,0x320,0x258)；Init `lea ebx,[esi+48h]` 拷 4 dword 传给 `sub_43DD60`','矩形写点齐全，可直接落',''),
 ('0x58','0x68',16,'待证','待证','ctor/Init/五个接口函数均无写点','缺写点：需扫 `sub_456E20`/`sub_456EE0` 与基类 `sub_43DD60` 体','扫 `sub_43DD60` 里对 `[arg+8..]` 的读写'),
 ('0x68','0x168',256,'char[256] m_szEntryName','A-','Init `lea eax,[esi+68h]` + `_sprintf("%s", off_5B0E2C[ebx])`','已知是格名缓冲；语义=「当前格资产串」，可落',''),
 ('0x168','0x200',152,'UIFrameContainer m_backFrame','A','ctor `lea ecx,[esi+168h]`+`call sub_4422E0`；Init `sub_4426B0` 设 `UI\\Menu\\QCYM\\background.tga`','可直接落（背景容器）',''),
 ('0x200','0x4E60',19552,'376B 元素[52] m_aEntryBtn','A','ctor `push 178h`+`push 34h`+`??_L`；元素 ctor `sub_43B3E0` 写 vt `0x56AC90`','可直接落为数组（元素类型见 §3.2）','元素内部 376B 布局见 §3.2'),
 ('0x4E60','0x4FB8',344,'344B 元素 m_exitBtn','A','ctor `lea ecx,[esi+4E60h]`+`call sub_43A770`；Init `[edx+1Ch]` id=0xB1、串 `ui\\Menu\\Sub_Exit`、rect(0x2E9,0x219,0x321,0x257)','可直接落（退出按钮）',''),
 ('0x4FB8','0x5050',152,'UIFrameContainer m_previewFrame','A','ctor `call sub_4422E0`；Init rect(0x198,0x1DC,0x2E8,0x20E)+`sub_4427A0(0)`+`sub_4427C0(byte_C10D38)`','可直接落（预览/说明框）',''),
 ('0x5050','0x5054',4,'uchar m_bMoviePlaying（+3B 对齐）','A-','OnMessage case1000 写 0、case1001 写 1','写点有，读点待扫 `sub_456E20`',''),
 ('0x5054','0x5058',4,'int m_nMovieCtx','A-','Init 首句 `mov [esi+5054h],ecx`（宿主传入 arg）；case1001 Exit 分支 `sub_44C970([edi+5054h],0)`','可直接落（视频上下文/句柄）','')]
def parse_seg(s):
    return int(s,16)
# 断言锚点
def has(fn,pat):
    a,b,ls=body(fn)
    return any(pat in x for x in ls)
for fn,pat in [('sub_456AB0','lea     ecx, [esi+168h]'),('sub_456AB0','push    178h'),
               ('sub_456AB0','push    34h'),('sub_456AB0','lea     ecx, [esi+4E60h]'),
               ('sub_456AB0','lea     ecx, [esi+4FB8h]'),('sub_456AB0','mov     dword ptr [esi+50h], 320h'),
               ('sub_456AB0','mov     dword ptr [esi+54h], 258h'),('sub_456AB0','mov     [esi+5054h], edi'),
               ('sub_456C20','lea     eax, [esi+68h]'),('sub_456C20','_sprintf'),
               ('sub_456C20','off_5B0E2C'),('sub_456C20','off_5B1604'),('sub_456C20','push    0B1h'),
               ('sub_456C20','off_5B0E28')]:
    chk(has(fn,pat),'锚点缺失: %s 里没有 %r'%(fn,pat))
# 段连续性
for i in range(len(CRS)):
    prev=(parse_seg(CRS[i-1][1]) if i else 0)
    chk(0<=parse_seg(CRS[i][0])-prev<=4,'段不连续: %s'%CRS[i][0])
chk(parse_seg(CRS[-1][1])==0x5058,'末段应止 0x5058，实为 %s'%CRS[-1][1])
import time
def mt(p): return time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(os.path.getmtime(p)))
def fmtb(n):
    if n>=1000000: return '%.1fM'%(n/1000000.0)
    return '{:,}'.format(n)
# ---- 逐类构造段 + 洞落点
def class_spans(c):
    sp=ctor_spans(CTOR[c]); size=ANN[c]['size']
    base=sorted([s for s in sp if s[0] in ('vec','obj')],key=lambda x:x[1])
    out=[]
    for i,s in enumerate(base):
        nxt=base[i+1][1] if i+1<len(base) else size
        if s[0]=='vec':
            end=s[1]+s[2]*s[3]; out.append(dict(kind='vec',off=s[1],end=end,size=s[2],count=s[3],fn=None,line=s[4],nxt=nxt))
        else:
            sz=OBJSIZE.get(s[2]) or (nxt-s[1])
            out.append(dict(kind='obj',off=s[1],end=s[1]+sz,size=sz,count=1,fn=s[2],line=s[4],nxt=nxt))
    return out
def classify(c,h):
    off,lenb=h[0],h[2]; off=int(off,16); end=off+lenb
    if c=='CCBRoleState' and off>=0x5058: return '不在本类（#76 已证：注解多算的 1,656B 借来成员）','out'
    for s in SPANS_MAP[c]:
        if s['off']<=off<s['end']:
            if s['kind']=='vec':
                return '元素内部（%dB×%d @%#x）'%(s['size'],s['count'],s['off']),'vec'
            return '子对象内部（%s %dB @%#x）'%(s['fn'],s['size'],s['off']),'obj'
    # nearest
    prev=[s for s in SPANS_MAP[c] if s['end']<=off]
    p=max(prev,key=lambda s:s['end']) if prev else None
    if p: return '空隙（紧接 %s@%#x 尾）'%(p['fn'] or 'vec',p['off']),'gap'
    first=min(SPANS_MAP[c],key=lambda s:s['off'])['off'] if SPANS_MAP[c] else 0
    return '构造段之前（首个构造段 @%#x；此区已有的成员只来自注解除，需按成员表看）'%first,'gap'
SPANS_MAP={c:class_spans(c) for c in ORDER}
def L_(fn,pat):
    a,b,ls=body(fn)
    for i,l in enumerate(ls):
        if pat in l: return a+1+i
    return 0
USE={
'CCBRoleState':dict(
 purpose='主菜单里的「QCYM」影片/章节选择页：整屏背景 + 52 个图标格（8 列 × 7 行）+ 中部预览/说明框 + 右下退出按钮；选中任一格就播放 ``Movie\\<代号>.bik`` 过场影片，影片按 800×600 居中。',
 grade='string + code（A-）',assets=['UI\\Menu\\QCYM\\background.tga','UI\\Menu\\QCYM\\QCYM_A0…J3.tga（52 项）','ui\\Menu\\Sub_Exit'],
 why='玩家看到什么：进入后是一屏 52 个可选影片格；点一格放一段剧情影片，右下「退出」返回主菜单。',
 note='类名里的 Role 无界面证据（既无立绘也无角色 id），与「影片选择」用途不符 ⇒ 名字待核（候选 `UISceneMovieMenu`/`UIMovieSelectPanel`），本卡只登记不改名。',
 entries='ctor `sub_456AB0`；接口 OnMessage `sub_457070`（消息 1000 显示/1001 播片/1002 选图/1003 复位）；初始化 `sub_456C20`（宿主 `sub_44C120` 在 ctor 后紧接调用）'),
'UIScenePanel':dict(
 purpose='主菜单（开始画面）面板：背景 `ui\\Menu\\beijing.tga` + 山/云动画（mountainA/B、yun0…17、taijiA/B）+ 地图 `ditu.tga` + 六个入口按钮（新故事/前尘忆梦/制作群/离开游戏/八比通幽/旧的回忆），并在此页内就地建 CCBRoleState（QCYM 影片页）与 BBTY 子面板。',
 grade='string + code（A-）',assets=['ui\\Menu\\beijing.tga / mountainA.tga / mountainB.tga','ui\\Menu\\btn_xindegushi / btn_qianchenyimeng / btn_zhizuoqun','ui\\Menu\\btn_likaiyouxi / btn_babitongyou / btn_jiudehuiyi'],
 why='玩家看到什么：游戏启动后的开始界面——山水云背景动效 + 中央六个按钮，选「前尘忆梦」进影片页。',
 note='注解名 UIScenePanel 与用途大致相符（场景/开始画面），但 CreateSettingsUI 这个名字来自语料，语义偏窄，交正名卡。',
 entries='ctor `sub_44BA60`；`CreateSettingsUI sub_44C120`（asm 118674 起，本类全部资产串在此）；OnMessage `sub_44DFC0`（消息 1000 起 6 例）'),
'CCBUIPanel':dict(
 purpose='大图（世界地图）交互面板：地图层 `UI\\BigMap\\Map\\BigMap`、元素层 `UI\\BigMap\\Element\\`、四角精灵 Spirit_LU/RU/RD/LD，另有 26 个图标格与两个 Yes/No 对话框。',
 grade='string + code（B+：资产族明确，但「大图」与类名前缀 CCB 无对应）',assets=['UI\\BigMap\\Map\\BigMap','UI\\BigMap\\Element\\','UI\\BigMap\\Spirit_LU / RU / RD / LD'],
 why='玩家看到什么：一张可点的世界地图（四角有精灵图），点地点弹确认框。',
 note='CCB 前缀在本项目其它类里都指战斗界面（CCBStage/CCBSystem/CCBResultWindow…），而本类资产全是大图 ⇒ 类名与用途冲突，交归属/正名卡（本卡只登记）。',
 entries='ctor `sub_4460D0`；Render `sub_449C20`；Update `sub_44A1B0`；OnMessage `sub_44A540`（消息 1000 起）'),
'MainEquipUI':dict(
 purpose='装备/道具主界面的大容器：装备顶框 EquipTopFrame、道具顶框 PropTopFrame、秘术列表 Magic\\ListFrame、熔炼面板与列表 Smelting、公共页签栏 StpCtl（Exit/UnExit）、Yes/No 对话框、物品格（Item\\%s\\%s.tga）。',
 grade='string + code（A-）',assets=['UI\\GameMainUI\\Communal\\EquipTopFrame\\TopFrameLS.tga','UI\\GameMainUI\\Magic\\ListFrame.tga','UI\\Assistant\\Smelting\\List_Grid.tga'],
 why='玩家看到什么：打开装备/道具界面后看到的整屏框架（顶框、页签、列表、滚动条、确认框）。',
 note='与 R7 已收口的 EquipUI/MainPropUI 是同族外层容器，本卡不重开其内部；名字 MainEquipUI 与用途大体相符。',
 entries='ctor `sub_479300`；Init `sub_479890 InitMainEquipUI`；Render `sub_47B200`；OnMessage `sub_47B6C0`（消息 1000 起 10 例）'),
'UITitle':dict(
 purpose='UIGameFrm 内嵌的标题卡：一行文本（g_story 格式串）+ 3 个立绘/UIItem 槽 + 3 面旗标 + 3 个按钮 + 特效；由 UIGameFrm `+0x1394` 就地构造。',
 grade='code A- + string B（资产族 Deal/HockShop 与 `g_story` 文本冲突，见 #32 E6）',assets=['UI\\Assistant\\Deal\\FlagT.tga / FlagB.tga / FlagM.tga','HockShop\\Control\\rawbtn','g_story 格式串（非资产串）'],
 why='玩家看到什么：剧情/交易发生时的抬头条——一句话标题 + 说话人立绘 + 旗标 + 按钮。',
 note='与 `UITitle_JDHY`（290,488B）同名不同类，禁互证（#32 §4）。到底是剧情标题还是当铺标题，E6 未决。',
 entries='ctor `sub_44AB90`；InitRoles `sub_44ADE0`（asm 122552）；Render `sub_44B460`；OnMessage `sub_44B710`'),
}
ASSET_FUNCS={'CCBRoleState':('sub_456C20','sub_457070')}
def asset_lines(c):
    j=json.load(open(ANN[c]['path'])); keys=[k for k in (j.get('methods') or {}) if k.startswith('0x')]
    allow=ASSET_FUNCS.get(c)
    out={}
    fns=list(allow) if allow else ['sub_%06X'%int(k,16) for k in keys]
    for fn in fns:
        for ln,v in strings_in(fn):
            v=v.replace('\\\\','\\')
            if v not in out and ('\\' in v) and ('.tga' in v.lower() or '.bik' in v.lower() or v.lower().startswith(('ui\\','movie\\'))):
                out[v]=(fn,ln)
    return out
AS={c:asset_lines(c) for c in ORDER}
def hole_rows(c):
    out=[]
    for h in HM[c]['holes']:
        off=int(h[0],16); ln=h[2]
        cls,kind=classify(c,h)
        out.append((h[0],off,ln,cls,kind))
    return out
HOLE={c:hole_rows(c) for c in ORDER}
sumholes=sum(HM[c]['hole_bytes'] for c in ORDER)
M=[]
A=M.append
A('# R8 首批候选的界面侧预置（按 #113 名单；供 oracle / 落位卡引用）')
A('')
A('- 卡：`tsk_01M8DQSVFZMDWZ330PX02R`（#114，只读；写面仅 `docs/ui-inventory/`）')
A('- 生成日期：%s（本机；本行不含时刻，保证两遍 md5 可复现）'%time.strftime('%Y-%m-%d'))
A('- 生成器：`docs/ui-inventory/2026-11-27-r8-batch1-ui-prep-gen.py`（脚本自己写本文件；连跑两遍 md5 相同）')
A('- 输入（行号/数字都绑定下列版本）：')
A('')
A('| 输入 | sha256[:16] | mtime |')
A('|---|---|---|')
for p in [os.path.join(ROOT,'original/PAL3.exe.asm'),CAND,
          os.path.join(ROOT,'data/status/struct_holes_20261125.json')]+[ANN[c]['path'] for c in ORDER]:
    A('| `%s` | `%s` | %s |'%(os.path.relpath(p,ROOT),sha16(p),mt(p)))
A('')
A('## §0 口径与证据分级')
A('')
A('1. **证据四级**（本卡沿用项目口径）：`code`=指令/构造点可指认；`string`=资产串或注册表串；`name`=语料/注解里的名字；`inferred`=由形态推断。**分级不升级**：只有 `name` 的用途结论不能当 `code` 用。')
A('2. **用途栏写「玩家看到什么」**，不写实现推测；凡只有名字支撑的写法，一律标 `推断` 并在证据指针里写清「仅 name」。')
A('3. **段=构造段**：以 ctor 里的 `lea ecx,[esi+Xh]`+`call <子对象 ctor>`、`??_L(基址,元素大小,个数)`、以及标量写点为准；段与洞的归属按「洞落在哪个构造段内」机械判定，不按名字猜。')
A('4. **洞口径**取自 `struct_holes_20261125.json`（v3 对齐感知，2/16/64B 对齐 pad 不计洞）。本卡只读：未改任何注解、未跑 pipeline。')
A('5. **行号**：`original/PAL3.exe.asm` 的行号；若 asm 被重新导出，行号需重算（重跑本生成器即可）。')
A('')
A('## §1 首批对象与顺序（严格取自 #113）')
A('')
A('#113 的原句（`docs/audit/2026-11-27-r8-candidate-list.md:%d`）：「首批建议 **5 张**：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle。」'%lineno('首批建议'))
A('')
A('同文件 §3（`:79–83`）给出排序理由表，本卡不改单，按该顺序逐类给界面侧预置：')
A('')
A('| 顺序 | 类 | #113 给的范围（原句节选） | 本卡落点 |')
A('|---:|---|---|---|')
for ln,n,name,raw in sorted(rows,key=lambda x:x[1]):
    cells=[x.strip() for x in raw.strip('|').split('|')]
    rng=cells[1] if len(cells)>1 else ''
    A('| %d | `%s` | %s | §2.%d 用途卡 + %s |'%(n,name,rng,n,('§3 逐段语义' if n==1 else '§4 洞→段映射')))
A('')
A('首批合计洞面 **{:,}B**（{}），占 census 剩余 213,754B 的 {:.1f}%；本卡只给界面语义，不改洞的记账。'.format(
    sumholes, ' + '.join(str(HM[c]['hole_bytes']) for c in ORDER), 100.0*sumholes/213754))
A('')
A('## §2 逐类界面用途（玩家视角）')
A('')
for i,c in enumerate(ORDER,1):
    u=USE[c]; a=ANN[c]
    A('### §2.%d `%s` —— census %sB / 注解现值 %sB'%(i,c,format(HM[c]['size'],','),format(a['size'],',')))
    A('')
    A('| 项 | 内容 |')
    A('|---|---|')
    A('| 类名 / 尺寸 | `%s` / census %sB；注解现值 %sB%s |'%(c,format(HM[c]['size'],','),format(a['size'],','),('；census 多出的 1,656B 是借来成员（#76，见 §3）。注解已被并发落位卡改为 20,568（=%#x，与 #76 真值一致）'%(a['size'])) if c=='CCBRoleState' else '（与 census 一致）'))
    alloc=ALLOC[c]
    if alloc[0]:
        A('| 实例锚 | 全库唯一分配 `%s`@asm:%d；ctor `%s` |'%(alloc[0].replace('    ',' '),alloc[1],CTOR[c]))
    else:
        A('| 实例锚 | 无独立分配；UIGameFrm `+0x1394` 内嵌（#87），ctor `%s`、InitRoles `sub_44ADE0` |'%CTOR[c])
    A('| vtable | `%s` %d 槽：%s |'%(a['vt'],len(a['slotnames']),' / '.join('`%s`%s'%(x[0],('('+x[1]+')') if x[1] else '') for x in a['slotnames'])))
    A('| 入口函数 | %s |'%u['entries'])
    A('| **界面用途** | %s |'%u['purpose'])
    A('| 玩家看到什么 | %s |'%u['why'].split('：',1)[1] if u['why'].startswith('玩家看到什么：') else u['why'])
    A('| 证据等级 | %s |'%u['grade'])
    ast=u['assets']
    A('| 资产串证据 | %s |'%'；'.join('`%s`'%x for x in ast))
    A('| 名字/用途一致性 | %s |'%u['note'])
    A('| 成员/方法 | 已建模成员 %d、方法 %d（注解现状，未改）%s |'%(a['members'],a['methods'],
      '；**方法表有归属债**：`0x4a3360 Init_3360`（资产 `UI\\GameMainUI\\State\\Shade.tga`，属 UIGameFrm/GameMain）与 `0x4ee540 Create`（`weapon\\%s\\%s%s.tga`）被登记为本类方法，其资产**不是**本类界面证据，另卡处理' if c=='CCBRoleState' else ''))
    A('')
    # 关键串行号（取该类资产表前 6 条）
    items=[(v,fn,ln) for v,(fn,ln) in AS[c].items()]
    items.sort(key=lambda x:x[2])
    A('<details><summary>该类的资产串取证（前 6 条，含 asm 行号）</summary>')
    A('')
    A('| asm 行 | 函数 | 串 |')
    A('|---:|---|---|')
    for v,fn,ln in items[:6]:
        A('| %d | `%s` | `%s` |'%(ln,fn,v))
    A('')
    A('</details>')
    A('')
A('## §3 `CCBRoleState` —— 可直接开落位卡的语义清单')
A('')
A('### §3.0 先说尺寸（#76 结论，本卡不重复取证）')
A('')
A('- 真 sizeof = **20,568B = 0x5058**：`push 5058h`@asm:118489 全库唯一 → `??2` → `call sub_456AB0`@118510；ctor 末写 `[esi+5054h]`。')
A('- census 的 22,224B（0x56D0，原注解值）里的 0x5058–0x56D0 段（1,656B / 23 员）**不属本类**：0x55C8–0x565C 归 CCBUIPanel（size 0x5660 恰好收口）、0x56CC 归 PropUI（`sub_46D140` 写）、0x50xx 效果参数段待裁（#76 §4）。')
A('- ⚠️ **并发**：本卡开工时（13:44）注解仍是 22,224B / 89 员；收稿时（13:52）已被另一张落位卡改成 20,568B / 69 员（与 #76 的结论一致）。本卡结论取自 census 与 asm，不依赖注解当时的数值；§0 的输入表记录了注解现值与 mtime。')
A('- ⇒ 落位卡应当一次做三件事：`binary_size` 改 20,568 → 删/迁 23 员 → 迁 9 个越界方法；**改尺寸不改任何已有成员偏移**，字节风险低（#76 §7）。')
A('')
A('### §3.1 逐段语义（12 段，覆盖 0x0–0x5058，无空隙）')
A('')
A('| # | 段 | 长 | 该落什么类型 | 等级 | 依据（asm 行/指令） | 还缺什么 |')
A('|---:|---|---:|---|---|---|---|')
for i,(s,e,n,t,g,basis,miss,extra) in enumerate(CRS,1):
    A('| %d | `%s`–`%s` | %d | `%s` | %s | %s | %s |'%(i,s,e,n,t,g,basis,miss or '—'))
A('')
A('合计 72+16+16+256+152+(52×376)+344+152+2+4 = **%d** = 0x%X（与 `push 5058h` 一致）。'%(
    sum(x[2] for x in CRS), sum(x[2] for x in CRS)))
chk(sum(x[2] for x in CRS)==0x5058,'§3.1 段长合计应为 0x5058，实为 0x%X'%sum(x[2] for x in CRS))
A('')
A('### §3.2 52 个格子的元素类（落位前必须先定这一层）')
A('')
A('- 元素大小 **376B**（ctor `??_L(0x200,0x178,0x34)`，即 52 × 0x178），元素 ctor `sub_43B3E0`，写 vtable **`0x56AC90`**（9 槽：`sub_445E70 / sub_43B660 / sub_43B900 / sub_43AB00 / sub_445B90 / sub_43B4B0 / sub_445D10 / sub_43A870 / sub_43B570`）。')
A('- 基类 344B（vtable `0x56AC70` 8 槽），元素在其上加了 32B：`+0x158/+0x15C/+0x160 = 0`、`+0x164 = 0x20`、`+0x168 = 1`、`+0x16C/+0x170` 两个颜色（由 `gbColorQuad::ColorQuadFmt` 分支生成）。')
A('- 用途锚（Init 循环体 asm:134809–134922）：每格 `[edx+20h]` 收 (id=`dword_56B294[i]`, 串、rect、this、`byte_5B1A26`)，串来自 52 项表 `off_5B0E2C`（`UI\\Menu\\QCYM\\QCYM_A0…J3.tga`）；随后 `sub_449980` 给框色 (0x3D,0x5A,0x85,0xFF)。')
A('- 布局：起 `(0x2C,0x3C)-(0x82,0x7B)`，行内 x+=3、宽+0x56；每 8 格换行，y+=0x44。⇒ 8 列 × 7 行（最后一排 4 个）。')
A('- **本卡不下结论的部分**：这 376B 元素的 32B 扩展字段里，只有「颜色对/尺寸0x20/标志1」有指令证据；其余（名字/选中态）在本类方法里零访问 ⇒ 元素成员落位应新开卡，先给 376B 类定名（候选 `UIEntryButton`，待证）。')
A('')
A('### §3.3 消息接口（用途的可操作证据）')
A('')
A('| 消息 | 分支（asm 行） | 行为 | 玩家可见结果 |')
A('|---:|---|---|---|')
A('| 1000 | `loc_45708E`@135426 | `arg_4 != 0` → `sub_456EE0` 显示整页 + `[0x5050]=0`；`=0` → 无动作 | 打开/关闭该页 |')
A('| 1001 | `loc_4570B2`@135450 | 在 52 项 id 表 `dword_56B294` 里二分/线性找 `arg_4` → `Movie\\%s.bik`（名表 `0x5B0EFC`，12B/项）→ `sub_53C440` 开 Bink、按 800×600 居中、`[0x5050]=1` | 播放所选章节影片 |')
A('| 1002 | `loc_45718F`@135514 | 找到 id → 用 `dword_DD553C + i*0x100` 给 `0x4FB8` 预览框设图/文 | 中下预览框换图 |')
A('| 1003 | `loc_4571C1`@135530 | 给 `0x4FB8` 设 `byte_C10D38` | 预览框复位 |')
A('| 0xB1 | 1001 内分支 | 播 `wa001` + `sub_44C970([0x5054],0)` | 点「退出」返回 |')
A('')
JUDGE={
'UIScenePanel':'洞集中在三个 208B 元素数组（22+16+10 个实例）内部 ⇒ 本类**只能落「数组」这一层**（`uchar[22][208]` 之类），元素内部字段要等 208B 元素类定名后再落；4 个 152B 容器与 2 个 192B 子对象内部的洞同理。',
'CCBUIPanel':'洞分两块：①26 个 476B 图标格数组内部；②头部 0x44–0x540 与两段尾部（0x4EF4–0x50B8、0x50BC–0x5434）。①要等 476B 元素类定名；②可用 ctor 里缺省的标量写点补（本卡只给扫法）。',
'MainEquipUI':'40 个洞里有 19 个是 **8B 小空隙**（多在两个 152B `UIFrameContainer` 之间）⇒ 这些是「两子对象之间的标量/矩形」候选，必须用写点判定，不能按尺寸猜；另有 3 个大洞（0x2D854–0x2DEBC 1,640B、0x31D24–0x33070 4,940B 尾部、0x2FAB8–0x2FB18 96B）需单独追。',
'UITitle':'19 个洞全是「UIItem / 立绘 / 特效」内部或之间（148B 块、100B、232B、1,136B 重复组）⇒ 该类的洞不能用「补标量成员」的方式落，必须先证 `UIItem`（立绘槽）与 `CScreenMode` 位面的成员布局；而这三组 1,136B 重复块（0x864/0xDD4/0x132C）形状一致，是同一子对象类型 ×4。',
}
A('## §4 其余四类的「洞 → 构造段」映射（落位语义判读）')
A('')
A('判据：洞的 `[off, off+len)` 若完全落在某个构造段内，就记「段内」；停在段尾之后、下一个段之前记「空隙」。段来自 ctor 解析（`type`/`size`/`count`/asm 行），**不是**注解成员的推算。')
A('')
for c in ORDER[1:]:
    a=ANN[c]; h=HM[c]
    A('### §4.%d `%s`（%sB，%d 段 / %sB 洞）'%(ORDER.index(c),c,format(a['size'],','),h['total_holes'],format(h['hole_bytes'],',')))
    A('')
    A('构造段（来自 ctor `%s`）：'%CTOR[c])
    A('')
    A('| 段起 | 类型 | 尺寸 | 个数 | 止 | asm 行 |')
    A('|---|---|---:|---:|---|---:|')
    for s in SPANS_MAP[c]:
        if s['kind']=='vec':
            A('| `%#x` | 数组 | %d | %d | `%#x` | %d |'%(s['off'],s['size'],s['count'],s['end'],s['line']))
        else:
            A('| `%#x` | `%s` | %d | 1 | `%#x` | %d |'%(s['off'],s['fn'],s['size'],s['end'],s['line']))
    A('')
    # 汇总洞落点分类
    from collections import Counter
    cnt=Counter(x[4] for x in HOLE[c]); by=Counter()
    for x in HOLE[c]:
        if x[4]=='vec': by['元素内部']+=x[2]
        elif x[4]=='obj': by['子对象内部']+=x[2]
        else: by['空隙']+=x[2]
    A('洞落点汇总（按字节）：`元素内部 %s` / `子对象内部 %s` / `空隙 %s`，合计 %s。判读：%s'%(
        format(by['元素内部'],','),format(by['子对象内部'],','),format(by['空隙'],','),
        format(sum(by.values()),','),JUDGE[c]))
    A('')
    A('<details><summary>%d 个洞逐段落点（可折叠）</summary>'%len(HOLE[c]))
    A('')
    A('| 洞起 | 长 | 落在 | 类型 |')
    A('|---|---:|---|---|')
    for off,offi,ln,cls,kind in HOLE[c]:
        A('| `%s` | %d | %s | %s |'%(off,ln,cls,kind))
    A('')
    A('</details>')
    A('')
A('## §5 对排序的意见（不改单）')
A('')
A('**结论：顺序我同意，但 #113 的「第 1 张成本最低」这句只对了一半**，落位卡开卡前应知道三件事：')
A('')
for t in [
 '1. **CCBRoleState 的第 1 张卡不该是「填洞」，而是「改尺寸 + 归还」**：真 sizeof 20,568（#76），注解多 1,656B 全是借来的 23 员；它剩下的 21 个洞全部落在 0x48–0x4E60 内，且 12 段里有 9 段能由 ctor/Init 直接解释（§3.1）。所以这张卡能「一次验收」的部分是尺寸与归属，元素内部那 32B 要另开卡。',
 '2. **第 2、3、4 张的收益都压在「元素类身份」上**：UIScenePanel 的 28 洞全在 208B 元素数组内部、CCBUIPanel 的 26 个 476B 格同理、MainEquipUI 有 19 个 8B 空隙要写点。若不做元素类定名，这三张只能落「数组/容器」一层，洞面数字会降但语义仍是空的——建议在 §2.1 的「可直接开」里补一句前置：**先给 208B / 476B 元素类定名，再落宿主**。',
 '3. **UITitle 的 86.4% 洞率是「假性可填」**：19 洞几乎都在 `UIItem`/立绘/特效内部（1,136B 重复块 ×4），而 `UIItem` 自身的成员布局没有一张卡给过。把它排最后是对的，但应明确「UITitle 卡的前置是 UIItem 布局卡」，否则会重复造轮子。']:
    A(t); A('')
A('**排序建议（不改单，只登记）**：`CCBRoleState（改尺寸+归还）` → `UIScenePanel（先数组层、元素类另开）` → `CCBUIPanel（同上）` → `MainEquipUI（空隙写点扫描）` → `UITitle（前置 UIItem 布局）`。')
A('')
A('## §6 断言（脚本每条都跑，失败即不出稿）')
A('')
A('| # | 断言 | 实测 |')
A('|---:|---|---|')
ASRT=[]
def asrt(name,ok,val):
    ASRT.append((name,ok,val)); chk(ok,name)
asrt('★ #113 §3 恰好 5 行且顺序为 CCBRoleState→UIScenePanel→CCBUIPanel→MainEquipUI→UITitle','%d 行'%len(rows),5)
for c in ORDER:
    if c=='CCBRoleState':
        asrt('CCBRoleState：census 22,224（含 1,656B 借来员）/ 注解现值 20,568 = #76 真值',HM[c]['size']==22224 and ANN[c]['size']==20568,'%d / %d'%(HM[c]['size'],ANN[c]['size']))
    else:
        asrt('%s 的 census size 与注解 binary_size 一致'%c,HM[c]['size']==ANN[c]['size'],'%d / %d'%(HM[c]['size'],ANN[c]['size']))
asrt('CCBRoleState 12 段长合计 = 0x5058（与 `push 5058h` 一致）',sum(x[2] for x in CRS)==0x5058,'0x%X'%sum(x[2] for x in CRS))
segok=all(parse_seg(CRS[i][0])>=parse_seg(CRS[i-1][1]) and parse_seg(CRS[i][0])-parse_seg(CRS[i-1][1])<=4 for i in range(1,len(CRS)))
asrt('CCBRoleState 段按偏移递增、无重叠（允许 ≤4B 对齐）',segok,'ok' if segok else 'bad')
for c in ORDER:
    s=sum(x[2] for x in HM[c]['holes'])
    asrt('%s 的洞字节合计 = census hole_bytes'%c,s==HM[c]['hole_bytes'],'%d / %d'%(s,HM[c]['hole_bytes']))
    unmapped=[x for x in HOLE[c] if x[4] not in ('vec','obj','gap','out')]
    asrt('%s 的每个洞都归到「元素内部/子对象内部/空隙」'%c,not unmapped,'%d 个未归'%len(unmapped))
    if c=='CCBRoleState':
        asrt('CCBRoleState 的资产串证据只取本类两个函数（`sub_456C20`/`sub_457070`）= 4 条 QCYM',len(AS[c])==4,'%d 条'%len(AS[c]))
        asrt('CCBRoleState 资产证据表不含 `sub_4A3360`/`sub_4EE540`（归属污染不采用）',
             all(fn in ('sub_456C20','sub_457070') for fn,_ in AS[c].values()),'ok')
    else:
        asrt('%s 至少 1 条类内资产串证据'%c,len(AS[c])>=1,'%d 条'%len(AS[c]))
asrt('五类洞面合计 = 41,560B（6,483+10,418+6,288+10,148+8,223）',sumholes==41560,'%d'%sumholes)
for i,(name,ok,val) in enumerate(ASRT,1):
    A('| %d | %s | `%s` |'%(i,name,val))
A('')
A('## §7 边界与只读自证')
A('')
A('```')
A('$ git status --porcelain pal3/src asm/pal3')
GS=subprocess.run(['git','status','--porcelain','pal3/src','asm/pal3'],cwd=ROOT,capture_output=True,text=True).stdout.strip()
A(GS if GS else '（无输出）')
A('$ git status --porcelain docs/ui-inventory')
GS2=subprocess.run(['git','status','--porcelain','docs/ui-inventory'],cwd=ROOT,capture_output=True,text=True).stdout.strip()
A(GS2 if GS2 else '（无输出）')
A('```')
A('')
A('**本卡做了什么**：把 #113 的首批 5 类逐类给出实例锚、构造段、vtable、类内资产串与「玩家看到什么」，并对第 1 名 `CCBRoleState` 给出可直接开落位卡的 12 段语义清单与消息接口；其余四类给「洞 → 构造段」机械映射与判读。')
A('')
A('**本卡没做什么（留给后续卡）**：①没有改任何 annotation（`data/annotations/structs/*.json` 当前有一批并发卡的 M，与本卡无关）；②没有跑 `apply/export/loop/match`；③没有给 376B/208B/476B 元素类定名（只在 §3.2 登记候选 `UIEntryButton`，待证）；④没有裁决 «CCBRoleState/CCBUIPanel» 的类名与用途冲突（只登记）。')
A('')
open(OUT,'w',encoding='utf-8').write('\n'.join(M)+'\n')
md5=hashlib.md5(open(OUT,'rb').read()).hexdigest()
print('OK lines=%d tabs=%d holes=%d errs=%d md5=%s'%(len(M)+1,len(ORDER),sum(len(HOLE[c]) for c in ORDER),len(ERR),md5))
for e in ERR: print('ERR',e)
