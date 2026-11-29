"""#198 R8-T9 UITitle_YXXX 落位（幂等，重跑安全）。

用法：
  python3 data/status/archive/r198_land.py            # 只打印将写的结构（不落盘）
  python3 data/status/archive/r198_land.py --apply    # 写 annotation + bases 裁决条目
旧 11 员快照只在文件不存在时生成，且从 git HEAD 的注解取，不用当前 known_members
（否则重跑会用 6 员覆盖已归档的 11 员快照）。
"""
import json, os, subprocess, sys

ROOT = '/home/peng/workspace/PAL3Decomp'
P = f'{ROOT}/data/annotations/structs/UITitle_YXXX.json'
ADJ = f'{ROOT}/data/status/bases_adjudications.json'
LEG = f'{ROOT}/data/status/archive/r198_uititle_yxxx_legacy_names_20261129.json'

d = json.load(open(P))
if d.get('binary_size') != 3832:
    sys.exit('size guard failed: binary_size != 3832')


def mem(name, tp, lvl, note, src):
    return {'name': name, 'type': tp, 'evidence_level': lvl, 'name_note': note, 'source': src}


new = {
    '0x48': mem('m_unk_0x48', 'unsigned char[320]', 'unverified',
                'C 级 header 复合区（#196 §4 段2）：只证到 [48] 子对象表指针、[4C]、[60]=800、[64]=600、[180]、[184] 六个写点，其余 314B 无逐字段证据，按 C 段留白不给类型/不给语义名。',
                '#196 §4 段2；ctor sub_47DCA0 写点见 asm:186171/186173/186176/186177/186178/186179'),
    '0x188': mem('m_prompt', 'UITextArea', 'A',
                 'UITextArea(192B) 成员，A 级：ctor 以 sub_444F60 构造，ecx=esi+0x188，紧接着 0x248 处构造下一个对象，间距 192B 与 UITextArea.binary_size 一致。',
                 '#196 §4 段3；ctor asm:186180 call sub_444F60'),
    '0x248': mem('m_frame', 'UIFrameContainer', 'A',
                 'UIFrameContainer(152B) 成员，A 级：ctor 以 sub_4422E0 构造，ecx=esi+0x248，止于 0x2E0，间距 152B 与类尺寸一致。',
                 '#196 §4 段4；ctor asm:186183 call sub_4422E0'),
    '0x2e0': mem('m_unk_0x2e0', 'unsigned char[1720]', 'unverified',
                 'B 级留白：#196 §4 段5 只证到 ctor 用 ??_L(0x2E0h,0x158h,5) 构造 5 个 344B 元素（元素 ctor sub_43A770、元素表 0x56AC70），但该元素类未登记（0x56AC70 ≠ UIButton 表 0x56AD64，槽函数全异），禁止写成 UIButton，也不发明新类名；按留白给字节视图。',
                 '#196 §4 段5；ctor asm:186191 ??_L(0x2E0,0x158,5)，元素表 0x56AC70（未登记）'),
    '0x998': mem('m_dialog', 'UIRoleDialog', 'A',
                 'UIRoleDialog(1,368B) 成员，A 级：ctor 以 sub_4A12F0 构造，ecx=esi+0x998，止于 0xEF0，间距与类尺寸一致；注解旧布局把按钮/静态排到 0x8B8，掩盖了这段真实对象。',
                 '#196 §4 段6；ctor asm:186194 call sub_4A12F0'),
    '0xef0': mem('m_unk_0xef0', 'unsigned char[8]', 'unverified',
                 'B 级 tail 8B（#196 §4 段7）：非纯 pad，0xEF5/0xEF6 两 byte 有方法写读（asm:186592/186593/186719/186720/186872/186906/186934/186935），语义未证，按 B 段留白不给类型。',
                 '#196 §4 段7'),
}

print('members', len(new), 'bases -> UIListBox', 'size', d['binary_size'])

if '--apply' in sys.argv:
    if not os.path.exists(LEG):
        head = json.loads(subprocess.check_output(['git', '-C', ROOT, 'show', 'HEAD:data/annotations/structs/UITitle_YXXX.json']))
        json.dump({'class': 'UITitle_YXXX',
                   'note': '#198 落位前旧 11 员快照（从 git HEAD 注解取，旧布局把 4 个按钮/静态排到 0x8B8，与 ctor 真实结构不符）',
                   'members': head['known_members']},
                  open(LEG, 'w'), ensure_ascii=False, indent=1)
        print('legacy snapshot written from HEAD')
    else:
        print('legacy snapshot exists, keep it')
    d2 = json.load(open(P))
    d2['known_members'] = new
    d2['bases'] = [{'name': 'UIListBox', 'offset': 0}]
    json.dump(d2, open(P, 'w'), ensure_ascii=False, indent=1)
    adj = json.load(open(ADJ))
    adj['UITitle_YXXX'] = {
        'bases': ['UIListBox'],
        'date': '2026-11-29',
        'ctor_evidence': 'ctor sub_47DCA0 首调 asm:186169 call sub_43DCD0（UIListBox ctor，体 asm:96584 mov [esi],offset off_56AD20），在写自表 asm:186196/186197 之前；类内写界到 [esi+0EF6h]，与 base_size 72 不冲突',
        'dtor_evidence': '自表 off_56B8A4 槽5 = 0x0047DD70 删除式 dtor（注解已登记 _scalar_dtor_DD70），slot3=0x0043DE40 与 UIListBox 槽3 同值',
        'verdict_by': '#198 卡面 item3 + #196 §4 段1/§6 建议',
    }
    json.dump(adj, open(ADJ, 'w'), ensure_ascii=False, indent=1)
    print('APPLIED')
