import re, json, sys

def parse(path, anchor):
    lines=open(path,encoding='utf-8').read().splitlines()
    i=next(k for k,l in enumerate(lines) if l.startswith(anchor))
    rows=[]
    for l in lines[i:]:
        if l.startswith('|') and re.match(r'\|\s*\d+\s*\|',l):
            rows.append([c.strip() for c in l.strip('|').split('|')])
        elif rows and not l.startswith('|'):
            break
    return rows

def num(s): return int(s.replace(',',''),0)

def render(rows, meta, title):
    assert len(rows)==len(meta), (title,len(rows),len(meta))
    out=[f"### {title}", "", "| # | 段偏移 | 长度(B) | 类型 | 拟用名 | 证据等级 | 证据指针 |", "|---:|---|---:|---|---|---|---|"]
    total=0; prev=0; bad=0
    for idx,(r,m) in enumerate(zip(rows,meta),1):
        if '–' in r[1]:
            a,b=r[1].split('–'); off=num(a); end=num(b); ln=num(r[2])
        else:
            off=num(r[1]); end=num(r[2]); ln=num(r[3])
        assert end-off==ln,(title,idx,off,end,ln)
        if off!=prev: bad+=1
        prev=end; total+=ln
        t,n,lv,ptr=m
        if lv in ('C','B-','C+'):
            n = n if '需补证' in n else n+'（实施时需补证）'
        out.append(f"| {idx} | 0x{off:X} | {ln:,} | {t} | {n} | {lv} | {ptr} |")
    out += ["", f"**闭合校验**：行数 {len(rows)}，段长求和 **{total:,} = 0x{total:X}**，连续断点 {bad}。", ""]
    return "\n".join(out), total, bad

MAIN=[('UIListBox 基类','（基类子对象）','A','sub_43DCD0 @asm212594 写 0x56AD20'),
('tagRECT + char[256]×2 + 16B 标量','m_header','A-','asm212595–212604 内联写；DisplayCaption/Update/OnMessage 访问'),
('uchar[6]+uchar[1]+dword（页标志）','m_pageFlags','A-','asm212596–212604；OnMessage 26 / HandleKeyInput 7'),
('UIFrameContainer 152B','m_topFrame0','A-','sub_4422E0 @asm212595；DisplayCaption 2'),
('UIFrameContainer 152B','m_topFrame1','A-','sub_4422E0 @asm212606'),
('UIFrameContainer 152B','m_topFrame2','A-','sub_4422E0 @asm212609；ShowSubPanels 2'),
('UIFrameContainer 152B（共用层页签栏左条）','—（共用层，不落成员）','A','sub_4422E0 + sub_491630 @asm213339 贴 StpBarL.tga'),
('UIFrameContainer 152B（共用层页签栏中条）','—（共用层，不落成员）','A','sub_491630 @asm213359 贴 StpBarM.tga'),
('UIFrameContainer 152B（共用层页签栏右条）','—（共用层，不落成员）','A','sub_491630 @asm213373 贴 StpBarR.tga'),
('UIButton 344B ×9（共用层页签）','—（共用层，不落成员）','A','sub_43A770 @212621–645 9 处；sub_491630 @213402–213440'),
('UIStatic 152B（共用层第 10 页签 Effect）','—（共用层，不落成员）','A','sub_4422E0 @212648；[0x1128] 走 CreateFromTemplate'),
('4×dword（共用层页签栏状态）','—（共用层，不落成员）','A-','A4 建栏 asm213436–213450 直写'),
('UIFrameContainer 152B','m_frame152_0','A-','sub_4422E0 @asm212651；Update 1'),
('UIFrameContainer 152B','m_frame152_1','A-','sub_4422E0 @asm212654；Update 1'),
('UIParticle[128]（584B×128）','m_particlePoolA','A-','??_L @asm212660：248h×80h + sub_4B4690'),
('UIParticle[128] + 140B 尾','m_particlePoolB','A-','??_L @asm212668；Render 5 / OnMessage 32（尾 140B 见 G7）'),
('5×0x26FC 页面记录（元素内部未拆）','m_pageRecords[5]','B','??_L @asm212676；ShowSubPanels 14；首尾 16B 待核（G7）'),
('UIFrameContainer 152B ×5','m_frame152_grp2[5]','A-','sub_4422E0 @212681–693'),
('16B 未构造','—（未构造）','C','G7：来源未定；补证：ctor 反汇编末段 + dtor 触达面'),
('5×852B 槽记录（3 dword+4 串+12 dword）','m_slotRecords[5]','B','循环 5 次 @asm212696；用途 inferred（G2）'),
('UIRoleDialog 1368B','m_roleDialog','A','sub_4A12F0 @asm212739；vtable 0x56E190'),
('UIButton 344B ×5','m_btn344_grp3[5]','A-','??_L @asm212744'),
('UIFrameContainer 152B ×6','m_frame152_grp3[6]','A-','sub_4422E0 @212749–764'),
('16B 未构造','—（未构造）','C','G7；补证：ctor 反汇编末段'),
('UIButton 344B ×5','m_btn344_grp4[5]','A-','??_L @asm212770；DisplayCaption 索引触达'),
('1×dword（=-1）','m_gaugeIndex','A-','ctor @asm212772–775 写 [0x3489C]=-1'),
('84B 控件（vtable 0x56ACFC，类名未证）','m_ctrl84','B-','sub_43D830 @asm212776；补证：0x56ACFC DATA XREF 与 84B 类登记'),
('UIFrameContainer 152B','m_frame152_2','A-','sub_4422E0 @asm212780'),
('UIFrameContainer 152B ×12','m_frame152_grp4[12]','A-','??_L @asm212786'),
('UIFrameContainer 152B','m_frame152_3','A-','sub_4422E0 @asm212791'),
('cls_43dfc0 1208B（列表控件）','m_itemList','A-','sub_43DFC0 @asm212794；OnMessage 8'),
('1×dword(-1) + 16B 未构造','m_listIndex','B-','ctor @212795–796；补证：16B 归属（dtor/方法访问面）'),
('UIButton 344B','m_btn344_5','A-','sub_43A770 @asm212797'),
('UIButton 344B','m_btn344_6','A-','sub_43A770 @asm212801'),
('UIButton 344B','m_btn344_7','A-','sub_43A770 @asm212804'),
('1×dword（=-1）','m_scaleIndex','A-','ctor @asm212806 写 [0x35A18]=-1'),
('UI3DCtrl 308B（vtable 0x56AC20）','m_scaleCtrl','A-','sub_439030 @asm212807；OnMessage 15')]

EQUIP=[('UIListBox 基类','（基类子对象）','A','sub_43DCD0 @asm223660 写 0x56AD20；本类 0x56E170 覆写'),
('tagRECT + char[256] + flags（588B）','m_header','A-','asm223669–681；Item\\%s\\%s.pol/.tga 拼接到 +0x68'),
('UIFrameContainer 152B','m_frame152_0','A-','sub_4422E0 @asm223682'),
('UIFrameContainer 152B','m_frame152_1','A-','sub_4422E0 @asm223685'),
('UIFrameContainer 152B','m_frame152_2','A-','sub_4422E0 @asm223688'),
('UIFrameContainer 152B（共用层 StpBarL）','—（共用层，不落成员）','A','sub_4422E0 @223691；A5 sub_4993D0 贴 off_56D648'),
('UIFrameContainer 152B（共用层 StpBarM）','—（共用层，不落成员）','A','A5 贴 off_56D64C'),
('UIFrameContainer 152B（共用层 StpBarR）','—（共用层，不落成员）','A','A5 贴 off_56D650'),
('UIButton 344B（共用层 State 页签）','—（共用层，不落成员）','A','A5 @224350 起；off_56D674'),
('UIButton 344B（共用层 Magic 页签）','—（共用层，不落成员）','A','off_56D678'),
('UIButton 344B（共用层 Equip 页签）','—（共用层，不落成员）','A','off_56D67C'),
('UIButton 344B（共用层 Prop 页签，身份页）','—（共用层，不落成员）','A','off_56D680；B5 用 UnProp.tga'),
('UIButton 344B（共用层 Sword 页签）','—（共用层，不落成员）','A','off_56D684；B5 受 byte_DE5F92'),
('UIButton 344B（共用层 JusticeBook 页签）','—（共用层，不落成员）','A','off_56D688；B5 受 byte_DE5F93'),
('UIButton 344B（共用层 Battle_Array 页签）','—（共用层，不落成员）','A','off_56D68C'),
('UIButton 344B（共用层 System 页签）','—（共用层，不落成员）','A','off_56D690'),
('UIButton 344B（共用层 Exit 页签）','—（共用层，不落成员）','A','off_56D694'),
('UIStatic 152B（共用层 Effect 页签）','—（共用层，不落成员）','A','off_56D658'),
('4×dword（共用层页签栏状态）','—（共用层，不落成员）','A-','A5 写 [esi+12D4h] 起'),
('UIFrameContainer 152B','m_frame152_3','A-','sub_4422E0 @asm223730；Update 1'),
('UIFrameContainer 152B','m_frame152_4','A-','sub_4422E0 @asm223733'),
('UIParticle[128]（584B×128）','m_particlePoolA','A-','??_L @asm223736；InitParticleEffects/UpdateDisplay'),
('UIParticle[128]（584B×128）','m_particlePoolB','A-','??_L @asm223744；仅 ctor/dtor'),
('140B 特效/渲染状态区','m_fxState','B','asm223863 清 2 dword；OnMessage 33 / Render 5；内部未拆'),
('UIRoleDialog 1368B','m_roleDialog','A','sub_4A12F0 @asm223749；vtable 0x56E190'),
('5×0x131C 记录（元素内部未拆）','m_pageRecords[5]','B','??_L @asm223755；OnMessage 5；字段语义未证'),
('UIFrameContainer 152B','m_frame152_5','A-','sub_4422E0 @asm223760'),
('UIFrameContainer 152B','m_frame152_6','A-','sub_4422E0 @asm223763'),
('UIFrameContainer 152B + 16B 尾','m_frame152_7','B-','sub_4422E0 @asm223766；补证：16B 尾归属'),
('UIFrameContainer 152B','m_frame152_8','A-','sub_4422E0 @asm223769'),
('UIFrameContainer 152B','m_frame152_9','A-','sub_4422E0 @asm223772'),
('6×344B 控件（ctor 未写 vtable）','m_ctrl344_grp','B+','??_L @asm223778；类型靠 344B 尺寸推定；补证：元素 vtable'),
('6×UIPushButton 248B','m_pushButtons[6]','A-','??_L @asm223786'),
('UIFrameContainer 152B','m_frame152_10','A-','sub_4422E0 @asm223791'),
('84B 控件（vtable 0x56ACFC，类名未证）','m_ctrl84','B-','sub_43D830 @asm223794；注解记 UI3DCtrl(308) 不符（G6）；补证：0x56ACFC DATA XREF'),
('UIFrameContainer 152B','m_frame152_11','A-','sub_4422E0 @asm223797'),
('UIFrameContainer 152B ×12','m_frame152_grp2[12]','A-','??_L @asm223803'),
('cls_43dfc0 1208B ×6（对话框）','m_dialogs[6]','A-','6×sub_43DFC0 @223808–823；vtable 0x56AD40'),
('5×52B tagPlayerSet','m_playerSets[5]','B','??_L @asm223829；无本类方法访问'),
('96B 未构造','—（未构造）','C','G4；补证：ctor 覆盖 + 方法访问面'),
('UIButton 344B','m_btn344_0','A-','sub_43A770 @asm223834'),
('UIButton 344B','m_btn344_1','A-','sub_43A770 @asm223837'),
('UIButton 344B','m_btn344_2','A-','sub_43A770 @asm223840'),
('1×dword（=-1）','m_sentinel','A-','asm223843 写 [0x2FCCC]=-1；OnMessage 3'),
('UI3DCtrl 308B（vtable 0x56AC20）','m_progressCtrl','A-','sub_439030 @asm223850；OnMessage 7'),
('UIParticle[60]（584B×60）','m_particlePoolC','A-','??_L @asm223859；HandleInput 34 / ResetProgressList 5'),
('UIParticle[60]（584B×60）','m_particlePoolD','A-','??_L @asm223863；Render 1'),
('80B 尾块未构造','—（未构造）','C','G4；census 最后一段洞；补证：ctor 零写 + 方法零访问已核，须判是否属下一对象')]

LINEUP=[('UIListBox 基类（注解写 UIFrameWnd，见 G）','（基类子对象）','A','sub_43DCD0 @asm187101 写 0x56AD20'),
('头块 296B：rect/800×600/i,j/buf[256]/m_Is[5]','m_header','A-','asm187104–187119；OnMessage 10 / ctor 5'),
('152B 容器（共用层 A1 页签栏）','—（共用层，不落成员）','A','A1 sub_4826A0；ctor 只建空容器，运行期灌入'),
('152B 容器（共用层 A1 页签栏）','—（共用层，不落成员）','A','同上'),
('152B 容器（共用层 StpBarL）','—（共用层，不落成员）','A','A1 落点 0x2A0；StpBarL.tga'),
('152B 容器（共用层 StpBarM）','—（共用层，不落成员）','A','A1 落点 0x338；StpBarM.tga'),
('152B 容器（共用层 StpBarR）','—（共用层，不落成员）','A','A1 落点 0x3D0；StpBarR.tga'),
('UIButton 344B（共用层 State 页签）','—（共用层，不落成员）','A','A1 落点 0x468；off_56B8DC'),
('UIButton 344B（共用层 Magic 页签）','—（共用层，不落成员）','A','A1 落点 0x5C0'),
('UIButton 344B（共用层 Equip 页签）','—（共用层，不落成员）','A','A1 落点 0x718'),
('UIButton 344B（共用层 Prop 页签）','—（共用层，不落成员）','A','A1 落点 0x870'),
('UIButton 344B（共用层 Sword 页签）','—（共用层，不落成员）','A','A1 落点 0x9C8；B1 受 byte_DE5F92'),
('UIButton 344B（共用层 JusticeBook 页签，身份页）','—（共用层，不落成员）','A','A1 落点 0xB20；B1 受 byte_DE5F93'),
('UIButton 344B（共用层 Battle_Array 页签）','—（共用层，不落成员）','A','A1 落点 0xC78'),
('UIButton 344B（共用层 System 页签）','—（共用层，不落成员）','A','A1 落点 0xDD0'),
('UIButton 344B（共用层 Exit 页签）','—（共用层，不落成员）','A','A1 落点 0xF28'),
('UIStatic 152B（共用层 Effect 页签）','—（共用层，不落成员）','A','A1 落点 0x1080'),
('4×dword（共用层页签栏状态）','—（共用层，不落成员）','A-','A1 写 0x1118–0x1124'),
('UIFrameContainer 152B','m_frame152_0','A-','sub_4422E0 @asm187154；Update 1'),
('UIFrameContainer 152B','m_frame152_1','A-','sub_4422E0 @asm187157；Update 1'),
('UIParticle[128]（584B×128）','m_particlePoolA','A-','??_L @asm187165–172'),
('UIParticle[128]（584B×128）','m_particlePoolB','A-','??_L @asm187173–180'),
('128B 未构造','—（未构造）','C','补证：ctor 未建、方法访问面；属对齐还是下一对象前置'),
('8B 数组 + 4B 索引','m_stateArray','B','asm187248 写 [0x25AE0]；Render 按索引取 [0x25AD8+eax]'),
('UI3DCtrl 308B','m_ctrl308_0','A-','sub_439030 @asm187182；Update 3 / OnMessage 22'),
('UI3DCtrl 308B','m_ctrl308_1','A-','sub_439030 @asm187185；Update 2'),
('UIFrameContainer 152B','m_frame152_2','A-','sub_4422E0 @asm187188'),
('UIFrameContainer 152B','m_frame152_3','A-','sub_4422E0 @asm187191'),
('UIFrameContainer 152B','m_frame152_4','A-','sub_4422E0 @asm187194'),
('UIFrameContainer 152B ×5','m_frame152_grp2[5]','A-','sub_4422E0 @asm187196–203'),
('UIFrameContainer 152B ×5','m_frame152_grp3[5]','A-','sub_4422E0 @asm187204–211'),
('UIFrameContainer 152B ×4','m_frame152_grp4[4]','A-','sub_4422E0 @asm187212–219'),
('64B 未构造','—（未构造）','C','补证：ctor 未建、方法访问面'),
('UIFrameContainer 152B','m_frame152_5','A-','sub_4422E0 @asm187221'),
('UIFrameContainer 152B','m_frame152_6','A-','sub_4422E0 @asm187224'),
('UIButton 344B','m_btn344_0','A-','sub_43A770 @asm187227；Update 3 / OnMessage 3'),
('UIButton 344B','m_btn344_1','A-','sub_43A770 @asm187230；Update 3 / OnMessage 1'),
('UIPushButton 248B','m_btn248_0','A-','sub_440740 @asm187233；OnMessage 26'),
('UIPushButton 248B','m_btn248_1','A-','sub_440740 @asm187236；OnMessage 28'),
('UIPushButton 248B','m_btn248_2','A-','sub_440740 @asm187239；OnMessage 26'),
('UIPushButton 248B','m_btn248_3','A-','sub_440740 @asm187242；OnMessage 26'),
('UIPushButton 248B','m_btn248_4','A-','sub_440740 @asm187245；OnMessage 26'),
('UIPushButton 248B','m_btn248_5','A-','sub_440740 @asm187248；OnMessage 26'),
('2432B 清零缓冲区','m_clearBuffer','B','sub_47EC00 @asm187249（this 在 edx）；内部未拆'),
('256B 状态块','m_stateBlock','B','sub_47EC00 写 0x27AD4..；Update 19 / OnMessage 135')]

specs=[('MainPropUI', 'docs/ui-inventory/2026-11-27-mainpropui-span-ui-semantics.md','## 1. 建链', MAIN, 219984),
('EquipUI','docs/ui-inventory/2026-11-27-equipui-span-ui-semantics.md','## §1 48 段分区总表', EQUIP, 266260),
('LineupUI','docs/ui-inventory/2026-11-27-lineupui-span-ui-semantics.md','## 1. ctor `sub_47E5C0`', LINEUP, 162772)]

out=[]
for name,path,anchor,meta,expect in specs:
    rows=parse(path,anchor)
    md,total,bad=render(rows,meta,name)
    assert total==expect,(name,total,expect)
    out.append(md)
    print(f"[{name}] rows={len(rows)} sum={total} bad={bad}")
open('/tmp/manifest_tables.md','w',encoding='utf-8').write("\n".join(out))
