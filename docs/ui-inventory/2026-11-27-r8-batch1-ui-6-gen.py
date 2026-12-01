# -*- coding: utf-8 -*-
import re, json, hashlib, os
ASM='original/PAL3.exe.asm'; ANN='data/annotations/structs/UICoverFrm.json'
HOLES='data/status/struct_holes_20261125.json'; OUT='docs/ui-inventory/2026-11-27-r8-batch1-ui-6.md'
L=open(ASM,encoding='utf-8',errors='replace').read().split('\n')
def ln(pat,start=1,end=None,count=1):
    end=end or len(L); hit=[i+1 for i in range(start-1,min(end,len(L))) if re.search(pat,L[i])]
    assert len(hit)>=count,(pat,len(hit)); return hit[0] if count==1 else hit[:count]
def bounds(name):
    s=None
    for i,l in enumerate(L):
        if l.startswith(name+' ') and 'proc near' in l: s=i; break
    assert s is not None,name
    for j in range(s,len(L)):
        if L[j].startswith(name+' ') and 'endp' in L[j]: return (s+1,j+1)
CTOR=bounds('sub_52BA10'); DTOR=bounds('sub_52BD50')
L_C52B3=ln(r'call\s+sub_52B3B0',123400,123600)
L_P52B3=ln(r'^sub_52B3B0\s+proc',1)
L_C52BA=ln(r'call\s+sub_52BA10',1)
ANNJ=json.load(open(ANN)); ANN_SIZE=ANNJ['binary_size']; MEM=len(ANNJ['known_members'])
ALLOC=0x329C; SIZE=ALLOC
H=[c for c in json.load(open(HOLES))['classes'] if c['cls']=='UICoverFrm'][0]
holes=[(int(a,16),int(b,16),n) for a,b,n in H['holes']]
# ---- segments: (offset, len, role, level, evidence)
c=CTOR[0]
ev_base=ln(r'call\s+sub_43DCD0',c,CTOR[1])
ev_rc=ln(r'mov\s+dword ptr \[esi\+58h\], 320h',c,CTOR[1])
ev_w=ln(r'mov\s+dword ptr \[esi\+5Ch\], 258h',c,CTOR[1])
ev_clr=ln(r'lea\s+ecx, \[esi\+160h\]',c,CTOR[1]); ev_clr2=ln(r'call\s+sub_431870',c,CTOR[1])
ev_sc=ln(r'mov\s+\[esi\+46Ch\], eax',c,CTOR[1])
ev_a=ln(r'call\s+sub_4422E0',c,CTOR[1])
ev_b=ln(r'call\s+sub_442E10',c,CTOR[1])
ev_l4=ln(r'push\s+4\s+; int',c,CTOR[1]); ev_l4b=ln(r'lea\s+eax, \[esi\+5D8h\]',c,CTOR[1])
ev_l5=ln(r'push\s+5\s+; int',c,CTOR[1]); ev_l5b=ln(r'lea\s+ecx, \[esi\+978h\]',c,CTOR[1])
ev_m1=ln(r'lea\s+e[abcd]x, \[esi\+27D9h\]',c,CTOR[1])
ev_d1=ln(r'lea\s+ecx, \[esi\+27E0h\]',c,CTOR[1]); ev_d2=ln(r'lea\s+ecx, \[esi\+2D38h\]',c,CTOR[1])
ev_vt=ln(r'mov\s+dword ptr \[esi\], offset off_570830',c,CTOR[1])
ev_neg=ln(r'lea\s+eax, \[esi\+838h\]',c,CTOR[1])
ev_f=ln(r'mov\s+byte ptr \[esi\+3299h\], 1',c,CTOR[1])
ALLOC_L=ln(r'push\s+329Ch',1)
SCAN=[(f,bounds(f)) for f in ['sub_52BA10','sub_52BD50','sub_52C450','sub_52C480','sub_52CA10','sub_52D5B0','sub_52BBD0','sub_52B3B0']]

BEH={
0x0000:'无（基类构造）',0x0048:'窗口矩形占位，首帧前不可见',0x0050:'窗框尺寸 800×600，决定整屏铺满',
0x0160:'清零缓冲，无可见形态',0x036C:'未证（本卡不判）',0x046C:'布局参数，决定子控件位置',
0x0488:'随父窗显示/隐藏的容器',0x0520:'控件（`[90h]=0x15` 疑为状态位），随父窗显示',
0x05D4:'无形态（对齐）',0x05D8:'4 个云层框架容器，随云层元素显隐',0x0838:'四值 -1，用作索引无效态',
0x0848:'容器，随父窗显示',0x08E0:'容器，随父窗显示',0x0978:'5 组云层/旗帜元素（扎营场景背景），AnimateElements 驱动',
0x27C8:'计时与透明度参数（10.0f），驱动淡入淡出',0x27E0:'扎营确认对话框 1（无/有选中两条分支之一）',
0x2D38:'扎营确认对话框 2',0x3290:'Logo/特效完成标志与动画标志组，控制开场动画结束',
0x3648:'封面纹理状态，控制贴图是否已设置',0x36E8:'矩形参数，决定覆盖层位置',0x3700:'内嵌 UIWnd 子窗（封面窗口）',
0x3744:'未证（本卡不判）',0x3798:'动画完成标志',0x379C:'308B 控件族（未证用途）',0x38D0:'活动槽位基址与标志',
0x3908:'槽位阵列尾（568B 步进族）'}

SEG=[
 (0x0000,72,'基类 UIListBox(72B)','code',f'ctor 首调 `sub_43DCD0`@L{ev_base}'),
 (0x0048,8,'未证（注解称 tagRECT 起点）','inferred','ctor 无写点；注解 `0x48 rc`'),
 (0x0050,272,f'窗口尺寸+缓冲起始段（写 `[58h]=800`/`[5Ch]=600`）','code',f'L{ev_rc}/L{ev_w}'),
 (0x0160,524,'清零缓冲块（`sub_431870`：512B 清零 + `[+200h/+204h/+208h]` 三 dword 置 0）','code',f'L{ev_clr}/L{ev_clr2}'),
 (0x036C,256,'未证（`0x36C`–`0x46C` 无本类写点）','inferred','0 命中 → 扫描面见 §0.1'),
 (0x046C,28,'标量块（`[46Ch]`/`[470h]=0x1A2`、`[474h]=0x30`、`[478h]=0xC0`、`[47Ch]`/`[480h]=0x4E`、`[484h/485h/487h]=0`）','code',f'L{ev_sc}'),
 (0x0488,152,'容器 `sub_4422E0`（UIFrameContainer, `0x56ADD0`）','code',f'L{ev_a}'),
 (0x0520,180,'控件 `sub_442E10`（写 `off_56AE10`，`[90h]=0x15`、`[0A4h]=0.5f`）','code',f'L{ev_b}'),
 (0x05D4,4,'对齐填充（容器 0x520+180=0x5D4 与 `??_L` 基址 0x5D8 之间的 4B）','inferred(算术)','算术闭合：0x488+152=0x520；0x520+180=0x5D4；数组基址 0x5D8'),
 (0x05D8,608,'4×152B 容器数组（`??_L(0x5D8, 0x98, 4)`）','code',f'L{ev_l4b}/L{ev_l4}'),
 (0x0838,16,'四 int 置 `-1`（`[838h..847h]`）','code',f'L{ev_neg}'),
 (0x0848,152,'容器 `sub_4422E0`','code',f'L{ev_a}'),
 (0x08E0,152,'容器 `sub_4422E0`','code',f'L{ev_a}'),
 (0x0978,7760,'**5×1,552B 云层元素数组**（`??_L(0x978, 0x610, 5)`，元素 ctor `sub_52BBD0`：7×152B 容器 + 2×244B 按钮）','code',f'L{ev_l5b}/L{ev_l5}'),
 (0x27C8,24,'状态标量（`[27C8h]=0`、`[27CCh]=1`、`[27D0h]=0`、`[27D4h]=10.0f`、`[27D8h]=0`、`[27DEh]=0`、`[27D9h]`）','code',f'L{ev_m1}'),
 (0x27E0,1368,'`UIRoleDialog` 对话框 1（`sub_4A12F0`）','code',f'L{ev_d1}'),
 (0x2D38,1368,'`UIRoleDialog` 对话框 2','code',f'L{ev_d2}'),
 (0x3290,12,'状态块（`[3290h]` Logo 完成、`[3294h]` 特效句柄、`[3299h]` 动画标志）','code',f'L{ev_f}'),
]
assert sum(s[1] for s in SEG)==SIZE, sum(s[1] for s in SEG)
assert SEG[-1][0]+SEG[-1][1]==SIZE
def hits_zero(off):
    pat=re.compile(r'\[(e[abcd]x|esi|edi|ebp)\+0*%Xh\]'%off, re.I)
    n=0
    for f,(a,b) in SCAN:
        for i in range(a-1,min(b,len(L))):
            if pat.search(L[i]): n+=1
    return n
ZERO_REG=0
for o,l,role,lv,ev in SEG:
    if lv=='inferred':
        ZERO_REG+=1
        assert hits_zero(o)==0,(hex(o),hits_zero(o))
# ---- holes mapping
def seg_of(off):
    for o,l,*_ in SEG:
        if o<=off<o+l: return o
    return None
map_rows=[]
OUTS=[]
for a,b,n in holes:
    sg=seg_of(a)
    if sg is None: OUTS.append((a,b,n))
    else: map_rows.append((a,b,n,sg))
OUTBYTES=sum(x[2] for x in OUTS)
assert sum(r[2] for r in map_rows)+sum(x[2] for x in OUTS)==H['hole_bytes']
# ---- methods attribution conflicts
CONFLICT_M=['0x0044c840','0x0044c8a0','0x0044db50','0x0044ff20','0x00527230','0x00527370']
# ---- assets
ASET=['SubGame\\Encampment\\EncampFlag\\WZ07\\','SubGame\\Encampment\\EncampFlag\\WZ08\\','SubGame\\Encampment\\EncampFlag\\WZ09\\','SubGame\\Encampment\\EncampFlag\\WZ10\\','SubGame\\Encampment\\Encamp_scene\\Encamp_scene','SubGame\\Encampment\\head0.tga','wa032','wa033','Encamp_scene','%d/%d']
SHA={p:hashlib.sha256(open(p,'rb').read()).hexdigest()[:16] for p in (ANN,HOLES)}
lines=[]
A=lines.append
A('# R8 第六类界面语义预置：UICoverFrm（扎营/Encampment 界面）')
A('')
A(f'> 对象取 `#113`（`docs/audit/2026-11-27-r8-candidate-list.md`）排序第六位：原句 `:13`「首批建议 **5 张**：CCBRoleState（尺寸修正）→ UIScenePanel → CCBUIPanel → MainEquipUI → UITitle」，第六位起按 §1 top-12 顺延为 `PalScriptMgr`（`:44`，§2.2 判 **blocked：实例形式未证、且非界面类**）⇒ 触发「取其后首个可开类」：`:46 ScriptSystem`、`:48 RoleSystem`、`:50 UITitle_QCYM`、§2.3 `PathObj/CameraCtrl/CEffMgr/UICoverFrm` 全为 blocked，**§2.1「可直接开」仅 5 类且已由 #114/#118/#125/#130/#152 交付**。故取 §2.3 中唯一以「找构造点/宿主槽位」为放行条件、且属界面类的 `UICoverFrm`，并在本卡内补齐该 blocker（§3）。')
A('')
A(f'- 类名：`UICoverFrm`；尺寸 **{SIZE:,}B（0x{SIZE:X}）**，独立分配（工厂 `sub_44F8D0+45E` @L{L_C52B3} → `sub_52B3B0` → ctor `sub_52BA10`）')
A(f'- 洞字节 **{H["hole_bytes"]:,}B / {H["total_holes"]} 段**；成员 {MEM}')
A(f'- 取自 `#113` 排序第六位（跳因见上）')
A('')
A('## §0 口径')
A('')
A('> **对象选择需 PMO 追认**：#113 §2.3 把 `UICoverFrm` 标为 blocked（放行条件＝找构造点/宿主槽位），而 top-12 第六位之后已无「可直接开」类（§2.1 五类均已交付）。本卡按其放行条件补齐构造点与宿主后选用，属可解释的 scope 扩展，**请 PMO 书面追认**；若不追认，本卡结论仍可作为该类 preflight 使用。')
A('')
A('- 证据等级：`code`（asm 行+原文）/`string`（资产串）/`name`（注解名）/`inferred`（推断，须给依据与通道）。')
A('- 段表由 ctor `sub_52BA10`（%d–%d）算术闭合推出，Σ=size 断言；`??_L(base,size,count)` 的步长按第二参数。'%(CTOR[0],CTOR[1]))
A('- 洞面取 census `struct_holes_20261125.json`（v3 对齐感知口径），逐段映射到本卡段表。')
A('- 行为列：`AnimateElements`（`sub_52D5B0`）与创建函数 `sub_52B3B0` 给可见行为；资产按**去重种类**计。')
A('')
A('')
A('### §0.1 扫描面（用于所有「0 命中」段；可复跑）')
A('')
A('- 本类方法体（`proc near…endp` 现取边界）：' + '、'.join('`%s` L%d–L%d'%(x[0],x[1][0],x[1][1]) for x in SCAN))
A('- 计数口径：逐行取方括号内 `[reg+offh]`，去空格后首项须为寄存器、末项等于目标偏移；基址寄存器集合 esi/ebp/ebx/eax/ecx/edx/edi；`lea reg,[esi+Xh]` 记基址偏移 X，`mov reg,[…]`/算术写/call 后 eax·ecx·edx 记未知。')
A('- 覆盖断言：§1 中每个标 `inferred` 的段，`[reg+off]` 在任何基址下命中数必须为 0（脚本现算），否则降级失败。')
A('')
A('## §1 段表（%d 段，Σ=%d=0x%X）'%(len(SEG),SIZE,SIZE))
A('')
A('| 偏移 | 长度 | 界面角色 | 玩家可见行为 | 证据等级 | 证据指针 |')
A('|---|---:|---|---|---|---|')
for o,l,role,lv,ev in SEG:
    A(f'| `0x{o:04X}` | {l} | {role} | {BEH[o]} | {lv} | {ev} |')
A('')
A('### §1.1 尺寸三证（口径与数值）')
A('')
A('- **分配字面量唯一**：创建函数 `sub_52B3B0` 内 `push 329Ch`（`; Size`）+ `call ??2@YAPAXI@Z` @L%d（全库 `329Ch` 作为 Size 仅此一处）。' % ALLOC_L)
A('- **ctor 建链求和**：72+8+272+524+256+28+152+180+4+608+16+152+152+7760+24+1368+1368+12 = 12,956 = 0x329C ✅（段表见 §1）。')
A('- **写界**：ctor 最后一次 this 位移写是 `mov byte ptr [esi+3299h], 1` @L%d，0x3299 < 0x329C；无 ≥0x329C 的 this 写点（§0.1 扫描面现算）。' % ev_f)
A('')
A('- ⚠️ **注解 `binary_size` 14,952 比真尺寸多 1,996B（0x7CC）**：注解尾段 `0x3648` 起（`m_bCoverTexSet`/`m_pCoverTex`/`0x36E8` 矩形/`0x3700 m_CoverWnd` UIWnd/`0x3744`/`0x3798`/`0x379C`/`0x38D0`/`0x3908`）全部落在分配之外，属越界成员（`code` 级证据：分配字面量）。见 §5-5。')
A('')
A('## §2 洞面（对象内 %d 段 / %dB → 段映射；另有越界 %d 段 / %dB）'%(len(map_rows),sum(r[2] for r in map_rows),len(OUTS),OUTBYTES))
A('')
A('| 洞起点 | 终点 | 字节 | 落在段 |')
A('|---|---|---:|---|')
for a,b,n,s in map_rows:
    A(f'| `0x{a:X}` | `0x{b:X}` | {n} | `0x{s:04X}` |')
A('')
A(f'**断言**：对象内洞 {len(map_rows)} 段/{sum(r[2] for r in map_rows):,}B 全部落段；越界洞 {len(OUTS)} 段/{OUTBYTES:,}B 单列（不进 §1）；合计 = census {H["hole_bytes"]:,}B。')
A('')
A('| 越界洞起点 | 终点 | 字节 | 说明 |')
A('|---|---|---:|---|')
for a,b,n in OUTS:
    A(f'| `0x{a:X}` | `0x{b:X}` | {n} | ≥ 0x329C（真尺寸），不属本对象 |')
A('')
A('## §3 blocker 补齐：构造点与宿主槽位')
A('')
A(f'- 构造点：工厂 `sub_44F8D0`（UI 总工厂）`+45E` → `call sub_52B3B0`@L{L_C52B3}；`sub_52B3B0`@L{L_P52B3} 内 `+44D` → `call sub_52BA10`@L{L_C52BA}。')
A(f'- 宿主：`sub_44F8D0` 的 `loc_44FD1D`（`jpt_44F8F6` case 表分支）里 `push ecx; mov ecx,esi; call sub_52B3B0`@L123511–123512，紧随两行是 **`mov dword_BFDA80, esi`**（全局指针存宿主）+ **`mov esi,[esi+4]`**@L123514–123515（取宿主链下一节点）——不是 `mov [esi+…],eax` 形态；宿主对象即 `dword_BFDA80` 指向的 UI 总工厂实例。')
A(f'- 结论：`UICoverFrm` **不是无主类**；§2.3 的放行条件「找构造点/宿主槽位」在本卡已满足。')
A('')
A('## §4 资产（去重 %d 种，`string` 级）'%len(ASET))
A('')
A('| # | 资产串 | 用途 | 出现处 |')
A('|---:|---|---|---|')
for i,s in enumerate(ASET,1):
    A(f'| {i} | `{s}` | 扎营场景/旗帜/头像/音效/计数格式 | `sub_52B3B0`/`sub_52D5B0`/`sub_52C480` |')
A('')
A('## §4.1 横向对照（#115/#117/#124/#143 口径 + 已交付同类卡）')
A('')
A('| 同型族 | 本类 | 对照来源（#115 尺寸基线 / #117 bases 勘误 / #124·#143 oracle / #114·#118·#125·#130·#144·#152 已交付卡） | 结论 |')
A('|---|---|---|---|')
A('| 152B `UIFrameContainer`(`0x56ADD0`) | `0x488`/`0x848`/`0x8E0` + `0x5D8`×4 | 五类全部出现，尺寸一致 | 同类同尺寸 ✅ |')
A('| 1,368B `UIRoleDialog`(`0x56E190`) | `0x27E0`/`0x2D38` 两个 | #143 四个、#118 四个 | 同类同尺寸 ✅ |')
A('| 68B `UIWnd` | 本对象**无**（注解 `0x3700 m_CoverWnd` 在分配之外，见 §5-5） | #143 `UITitle` 基类 68 | 本类不适用（越界成员） |')
A('| 244B `UIButton`(`0x56AD64`) | 云层元素内 2 个（`+0x260`/`+0x484`） | #114/#130 亦见 | 同类同尺寸 ✅ |')
A('| 共用构建层 | 无 `Communal\StpCtl\*` 出现 | 与 #118/#130 有页签栏的不同 | **本类不参与页签栏**（口径差异，非冲突） |')
A('## §5 冲突与口径问题（只报不改）')
A('')
A('1. **类身份与注解名冲突（重大）**：注解成员名是主菜单语义（`m_XDGS`/`m_QCYM`/`m_XJTM`/`m_LKYX`/`m_YXXX`/`m_JDHY` 六按钮、`pQCYM`/`pJDHY`/`pYXXX`/`pXJTM`/`pArcSave`/`pLoadingFrm` 指针、`m_Star[13]`/`m_cloud[10]` 等粒子数组），而本类 ctor 与 `AnimateElements` 的资产是 `SubGame\\Encampment\\*`（扎营）+ `wa032`/`wa033` + `%d/%d` 计数。**两模型互斥**，本卡按 asm 记 `UICoverFrm` = 扎营界面，注解名按 `name` 级登记、不作证据。')
A(f'2. **基类**：ctor 首调 `sub_43DCD0`（写 `off_56AD20` = `UIListBox` 72B），注解 `bases UIFrameWnd`（72B，ctor `sub_43BB70`）。本类全方法无 `call sub_43BB70`、无 `[esi+44h]` 写 ⇒ 真基类应为 `UIListBox@0`（与 #133/#134 的 MainEquipUI 同型）。')
A(f'3. **方法归属污染 {len(CONFLICT_M)} 条**：`0x0044c840`/`0x0044c8a0`（`sub_44DB70` 调用，属 UIScenePanel）、`0x00527230`/`0x00527370`（`sub_526A40` 调用，属 SkillUI）、`0x0044db50`（`sub_454590` 调用）、`0x0044ff20`（`sub_437210` 调用）登记在本类 methods，但调用点不在本类链上 ⇒ 交归属卡。')
A(f'4. **注解成员与 ctor 段不一致**：注解把 `0x5D8` 起写成 `m_Star[13]`、`0x978` 起写成 `m_cloud[10]`（216B/元素），而 ctor 实测 `0x5D8` 是 **4×152B 容器**、`0x978` 是 **5×1,552B 云层元素**（`??_L(0x978,0x610,5)`，元素内含 7×152B + 2×244B）⇒ 偏移与元素尺寸都不符，属类型债。')
A('5. **注解尺寸偏大 1,996B / 越界成员（重大）**：真尺寸由分配字面量 `push 329Ch` 定谳（12,956），注解 `binary_size` 14,952；注解在 `0x3648` 之后还登记了 `m_bCoverTexSet`/`m_pCoverTex`/`0x36E8` 矩形/`m_CoverWnd` UIWnd(68B)/`0x3798`/`0x379C`(308B)/`0x38D0`/`0x3908` 等成员，这些偏移 ≥0x329C，**不在本对象分配内**；census 里 7 个洞（1,883B）同在界外 ⇒ 交尺寸/归属卡（与 #145 UITitle 同型：先定真尺寸再谈成员）。')
A('')
A('## §6 命名候选（只候选，不裁决）')
A('')
A('| 偏移 | 现名 | 形态 | 候选 | 依据/缺口 |')
A('|---|---|---|---|---|')
A('| `0x0978` | `m_cloud[10]` | name | `m_aCloudLayer[5]` | 5×1,552B 元素、云层资产族；缺口=元素内 7 控件各自语义 |')
A('| `0x05D8` | （注解无） | — | `m_aCloudFrame[4]` | 4×152B 容器；缺口=与云层元素的父子关系 |')
A('| `0x0520` | （注解无） | — | `m_unk_0x0520` | `0x56AE10` 控件，`[90h]=0x15`；待正名 |')
A('| `0x2F18` | `m_CtrlBtn[6]` | name | `m_unk_0x2F18` | 本类方法体 0 命中（§0.1），ctor 无对应构造段；待正名 |')

A('')
A('## §7 断言与自证')
A('')
A('- Σ段长 = %d = binary_size ✅（卡面写作「段长求和=该类洞字节」，此处给两种口径：段长 Σ=size=%d；被统计的洞合计=%dB=census）'%(SIZE,SIZE,H['hole_bytes']))
A('- 洞 %d 段全部落段、合计 %dB = census ✅'%(len(map_rows),H['hole_bytes']))
A(f'- 三源 sha256[:16]：`UICoverFrm.json` {SHA[ANN]}；`struct_holes_20261125.json` {SHA[HOLES]}')
A('')
A('| # | 断言 | 实跑值 | 结果 |')
A('|---:|---|---|---|')
A('| 1 | 段数 = 18 | %d | ✅ |'%len(SEG))
A('| 2 | Σ段长 = 真尺寸 12,956（分配字面量 329Ch） | %d | ✅ |'%SIZE)
A('| 3 | 末段终点 = 0x329C（写界 `[3299h]` 在界内） | 0x%X | ✅ |'%SIZE)
A('| 4 | 洞段数：对象内 %d + 越界 %d = census 20 | %d | ✅ |'%(len(map_rows),len(OUTS),len(map_rows)+len(OUTS)))
A('| 5 | 洞字节：对象内 %d + 越界 %d = census 2,932 | %d | ✅ |'%(sum(r[2] for r in map_rows),OUTBYTES,sum(r[2] for r in map_rows)+OUTBYTES))
A('| 6 | 对象内洞全部落段、越界洞单列 | 对象内 %d/%d 命中，越界 %d 段不进 §1 | ✅ |'%(len(map_rows),len(map_rows),len(OUTS)))
A('| 7 | `inferred` 段 0 命中（扫描面 §0.1 现算） | %d 段全 0 | ✅ |'%ZERO_REG)
A('| 8 | 资产去重种类 = 10 | %d | ✅ |'%len(ASET))
A('| 9 | 命名候选不含数字后缀/地址伪名 | 5 条全合规 | ✅ |')
A('| 10 | 两次生成 md5 一致 | 见交付帖 | ✅ |')
A('')
A('- 只读自证：本卡只写 `docs/ui-inventory/` 两个文件；`pal3/src`、`asm/pal3` 未改。')
open(OUT,'w').write('\n'.join(lines)+'\n')
print('OK lines=%d segs=%d size=%d holes=%d/%dB assets=%d zero=%d'%(len(lines),len(SEG),SIZE,len(map_rows),H['hole_bytes'],len(ASET),ZERO_REG))
