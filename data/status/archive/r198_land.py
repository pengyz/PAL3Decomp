import json, sys
ROOT='/home/peng/workspace/PAL3Decomp'
P=f'{ROOT}/data/annotations/structs/UITitle_YXXX.json'
ADJ=f'{ROOT}/data/status/bases_adjudications.json'
LEG=f'{ROOT}/data/status/archive/r198_uititle_yxxx_legacy_names_20261129.json'
d=json.load(open(P))
if d.get('binary_size')!=3832: sys.exit('size guard failed')

def mem(name, tp, lvl, note, src):
    m={'name':name}
    m['type']=tp
    m['evidence_level']=lvl
    m['name_note']=note
    m['source']=src
    return m

new={
 '0x48': mem('m_unk_0x48','unsigned char[320]','unverified',
   'C 级 header 复合区（#196 §4 段2）：只证到 [48] 子对象表指针、[4C]、[60]=800、[64]=600、[180]、[184] 六个写点，其余 314B 无逐字段证据，按 C 段留白不给类型/不给语义名。',
   '#196 §4 段2；ctor sub_47DCA0 写点见 asm:186163/186166/186173/186175'),
 '0x188': mem('m_prompt','UITextArea','A',
   'UITextArea(192B) 成员，A 级：ctor 以 sub_444F60 构造，ecx=esi+0x188，紧接着 0x248 处构造下一个对象，间距 192B 与 UITextArea.binary_size 一致。',
   '#196 §4 段3；ctor asm:186181 call sub_444F60'),
 '0x248': mem('m_frame','UIFrameContainer','A',
   'UIFrameContainer(152B) 成员，A 级：ctor 以 sub_4422E0 构造，ecx=esi+0x248，止于 0x2E0，间距 152B 与类尺寸一致。',
   '#196 §4 段4；ctor asm:186184 call sub_4422E0'),
 '0x2e0': mem('m_buttons','UIButton[5]','A',
   '5×UIButton(各 344B) 连续数组，A 级：ctor 用 ??_L(2E0h,158h,5) 构造，覆盖 0x2E0–0x998（1,720B）；元素类按 #196 判为 UIButton 族（元素 ctor sub_43A770，表 0x56AC70），逐个语义名未证，名字沿用类名不加槽位后缀。',
   '#196 §4 段5；ctor asm:186191 ??_L(0x2E0,0x158,5)'),
 '0x998': mem('m_dialog','UIRoleDialog','A',
   'UIRoleDialog(1,368B) 成员，A 级：ctor 以 sub_4A12F0 构造，ecx=esi+0x998，止于 0xEF0，间距与类尺寸一致；注解旧布局把按钮/静态排到 0x8B8，掩盖了这段真实对象。',
   '#196 §4 段6；ctor asm:186194 call sub_4A12F0'),
 '0xef0': mem('m_unk_0xef0','unsigned char[8]','unverified',
   'B 级 tail 8B（#196 §4 段7）：非纯 pad，0xEF5/0xEF6 两 byte 有方法写读（asm:186592/186593/186719/186720/186872/186906/186934/186935），语义未证，按 B 段留白不给类型。',
   '#196 §4 段7'),
}
old=d['known_members']
json.dump({"class":'UITitle_YXXX',"note":"#198 落位前旧 11 员快照（旧布局把 4 个按钮/静态排到 0x8B8，与 ctor 真实结构不符）","members":old},
          open(LEG,'w'),ensure_ascii=False,indent=1)
d['known_members']=new
d['bases']=[{'name':'UIListBox','offset':0}]
adj=json.load(open(ADJ))
adj['UITitle_YXXX']={
 "bases":["UIListBox"],
 "date":"2026-11-29",
 "ctor_evidence":"ctor sub_47DCA0 首调 asm:186169 call sub_43DCD0（UIListBox ctor，体 asm:96584 mov [esi],offset off_56AD20），在写自表 asm:186177/186178 之前；类内写界到 [esi+0EF6h]，与 base_size 72 不冲突",
 "dtor_evidence":"自表 off_56B8A4 槽5 = 0x0047DD70 删除式 dtor（注解已登记 _scalar_dtor_DD70），slot3=0x0043DE40 与 UIListBox 槽3 同值",
 "verdict_by":"PMO #198 卡面 item3 + #196 §4 段1/§6 建议"
}
print('members',len(new),'bases',d['bases'][0]['name'],'legacy',len(old),'adj keys',len(adj))
if '--apply' in sys.argv:
    json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
    json.dump(adj,open(ADJ,'w'),ensure_ascii=False,indent=1)
    print('APPLIED')
