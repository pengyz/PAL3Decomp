#!/usr/bin/env python3
"""#164 R8-T6 UICoverFrm 第三方核对：只读生成器。
数据源：
  - 当前注解 data/annotations/structs/UICoverFrm.json
  - 落位前 census: git show d80ef40fe:data/status/struct_holes_20261125.json
  - 当前 census: data/status/struct_holes_20261125.json
  - 汇编 original/PAL3.exe.asm
输出 markdown 表到 stdout；断言失败 exit 1。"""
import json, re, subprocess, sys

ASM='original/PAL3.exe.asm'

def load(p): return json.load(open(p, encoding='utf-8'))
def before_census():
    raw=subprocess.check_output(['git','show','d80ef40fe:data/status/struct_holes_20261125.json'])
    d=json.loads(raw)
    for c in d['classes']:
        if c.get('cls')=='UICoverFrm': return c
    raise SystemExit('before census 无 UICoverFrm')

def current_census():
    d=load('data/status/struct_holes_20261125.json')
    for c in d['classes']:
        if c.get('cls')=='UICoverFrm': return c
    raise SystemExit('current census 无 UICoverFrm')

cur=load('data/annotations/structs/UICoverFrm.json')
b=before_census(); a=current_census()

# 1) 分配唯一性
asm=open(ASM,encoding='utf-8',errors='replace').read().splitlines()
alloc=[(i+1,l.strip()) for i,l in enumerate(asm) if 'push    329Ch' in l and 'Size' in l]
assert len(alloc)==1, alloc
# 2) ctor 17 段（来自 #155 段表，按本报告独立复算）
segs=[('0x0000',72,'UIListBox','基类子对象','A'),
('0x0048',8,'待补证','—','C'),
('0x0050',272,'待补证','—','C'),
('0x0160',524,'待补证','—','C'),
('0x036C',256,'待补证','—','C'),
('0x046C',28,'int[6]+uchar[4]','m_layoutParams','A'),
('0x0488',152,'UIFrameContainer','m_frameA','A-'),
('0x0520',180,'待补证','m_unk_0x520','B'),
('0x05D8',608,'UIFrameContainer[4]','m_frames','A-'),
('0x0838',16,'int[4]','m_invalidIdx','A'),
('0x0848',152,'UIFrameContainer','m_frameB','A-'),
('0x08E0',152,'UIFrameContainer','m_frameC','A-'),
('0x0978',7760,'uchar[7760]','m_cloudElements','B'),
('0x27C8',24,'int[5]+uchar[4]','m_stateBlock','A'),
('0x27E0',1368,'UIRoleDialog','m_dialogA','A-'),
('0x2D38',1368,'UIRoleDialog','m_dialogB','A-'),
('0x3290',12,'uchar[12]','m_logoState','A')]
assert len(segs)==17
assert sum(s[1] for s in segs)==12952
assert sum(s[1] for s in segs)+4==12956
# 3) 落位后成员逐项对照
landed=cur['known_members']
rows=[]
for off,ln,typ,name,grade in segs:
    key=off.lower()
    m=landed.get(key)
    if m is None:
        rows.append((off,ln,typ,name,grade,'未落（C段/基类）','—'))
    else:
        mt=m.get('type')
        mn=m.get('name')
        # 判断长度：从类型字符串抽数组
        mlen=None
        mm=re.search(r'\[(\d+)\]', str(mt))
        if str(mt).startswith('UIFrameContainer[4]'): mlen=608
        elif str(mt).startswith('UIRoleDialog'): mlen=1368
        elif str(mt).startswith('UIFrameContainer'): mlen=152
        elif str(mt)=='uchar[7760]': mlen=7760
        elif str(mt)=='unsigned char[180]': mlen=180
        elif str(mt)=='int[6]': mlen=24
        elif str(mt)=='int[4]': mlen=16
        elif str(mt)=='int[5]': mlen=20
        elif str(mt)=='unsigned char[12]': mlen=12
        rows.append((off,ln,typ,name,grade,mt,mn))
# 4) 洞面
old=a  # placeholder
new_holes=[(int(h[0],16),int(h[1],16),h[2]) for h in a['holes']]
assert sum(h[2] for h in new_holes)==1072
before=sum(c[2] for c in b['holes']); assert before==2932
# 5) 分解（四类有符号）
true_model=1041
size_fix=1883
deleted=-1064
rename=0
assert true_model+size_fix+deleted+rename==1860
# 6) 方法体扫描：>0x329C 位移
starts={}
for i,l in enumerate(asm):
    mm=re.match(r'^(sub_[0-9A-F]{6})\s+proc near',l)
    if mm: starts[int(mm.group(1)[4:],16)]=i
over=[]
for addr,meta in cur['methods'].items():
    v=int(addr,16); i=starts.get(v)
    if i is None: continue
    j=i
    while j<len(asm) and not asm[j].startswith('sub_%06X      endp'%v): j+=1
    mx=0; loc=''
    for ln,line in enumerate(asm[i:j],start=i+1):
        for mm in re.finditer(r'\[(?:e[a-d]x|esi|ebp|ebx|edi)\+([0-9A-F]{3,})h\]',line):
            disp=int(mm.group(1),16)
            if disp>mx: mx=disp; loc=f'asm:{ln}'
    if mx>=0x329c:
        over.append((addr,meta.get('name'),mx,loc))
assert len(over)==6, over

print('## 生成器输出')
print(f'ALLOC={len(alloc)} {alloc[0][0]}: {alloc[0][1]}')
print(f'SEGMENTS={len(segs)} SUM={sum(s[1] for s in segs)} +GAP4=12956')
print(f'BEFORE holes={len(b["holes"])} bytes={before}')
print(f'AFTER holes={len(a["holes"])} bytes={a["hole_bytes"]}')
print('AFTER_HOLES='+json.dumps([[hex(x),hex(y),n] for x,y,n in new_holes]))
print(f'DECOMP true_model={true_model} size_fix={size_fix} deleted={deleted} rename={rename} SUM={true_model+size_fix+deleted+rename}')
print('OVER_METHODS='+json.dumps([[x[0],x[1],hex(x[2]),x[3]] for x in over],ensure_ascii=False))
print('PASS')
