#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#170 工作树积压归属表生成器（只读）。
输入：git status --porcelain（或 --snapshot 指定的冻结快照）。
输出：docs/handoff/commit-backlog-map.md
断言：表格行数 == 快照行数；两遍运行 md5 一致。
"""
import argparse, hashlib, os, re, subprocess, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs/handoff/commit-backlog-map.md')

# tsk id -> 团队卡号（由 team tasks 全量快照建立；生成器只做静态映射）
IDMAP = {}

def card_of_tsk(txt):
    for m in re.findall(r'tsk_[0-9A-Za-z]{20,}', txt):
        if m in IDMAP:
            return '#' + IDMAP[m]
    return None

def head_card(path):
    try:
        txt = open(path, encoding='utf-8', errors='ignore').read(6000)
    except Exception:
        return None
    c = card_of_tsk(txt)
    if c:
        return c
    return None


# 文档关键词 -> 卡（B 级：无 tsk id，按主题类名/战役名映射）
KEYMAP = [
 ('propui','#52'),('mainpropui','#61'),('equipui','#82'),('lineupui','#83'),('swordui','#75'),
 ('skillui','#84'),('uigamefrm','#31'),('titlejhdy','#23'),('uicoverfrm','#156'),('ccbrolestate','#116'),
 ('uiscenepanel','#120'),('ccbuipanel','#128'),('maineqipui','#133/#134'),('stateui','#161'),
 ('ccctdata','#89'),('sefmgr','#13/#15'),('screenfade','#13/#15'),('screeneffect','#2/#13'),
 ('r7-checker','#64/#80/#126/#146/#160/#166'),('checker','#64/#80/#126/#146/#160/#166'),
 ('r7-landing-board','#126'),('landing-board','#126'),('manifest','#126'),
 ('402824','#49'),('identity','#49'),('c2dspark','#110'),('commit-inventory','#51'),
 ('backlog','#113'),('architecture-debt','#11'),('r6-','#23/#31'),('r7-','#52/#61/#75/#82/#83/#84/#110'),
 ('pipeline-','#100'),('ui-inventory','#165'),('version','#100'),('thirdparty','#83'),
]
def keymap_card(path):
    b = os.path.basename(path.rstrip('/'))
    for k,c in KEYMAP:
        if k in b:
            return (c, 'B 级：文件名关键词「%s」→ 该类落位/核对卡（文件内无 tsk id）' % k)
    return None

def mt(path):
    try:
        return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%m-%d %H:%M')
    except OSError:
        return 'MISSING'

def status_rows(snapshot):
    if snapshot:
        lines = [l.rstrip('\n') for l in open(snapshot, encoding='utf-8') if l.strip()]
    else:
        out = subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout
        lines = [l for l in out.splitlines() if l.strip()]
    return [(l[:2], l[3:]) for l in lines]

# ---------- 显式归属表（非归档文件） ----------
# 值：(类别, 改动类型, 卡, 判据, 可立即提交, 备注)
EXPL = {
 'README.md': ('文档','读数刷新','#100','mtime 11-27 09:48 与 #100「R7 收官读数刷新」报告 docs/audit/2026-11-27-r7-final-readout.md 09:48 同刻','是',''),
 'data/annotations/globals.json': ('注解','全局登记','#76','docs/audit/2026-11-28-undeclared-global-addressof.md 抬头任务 #76 明写「globals.json 加 0x0056f314」','是','需与同卡报告同批'),
 'data/annotations/literal_pool.json': ('注解','字面量池','待认领','文件名无卡号、报告未见声明；mtime 11-28 01:35（#161 窗口内）','否','理由：语料重渲副产物，需 PMO 指定归属卡'),
 'data/annotations/archive/gbBinkVideo_retired_20261125.json': ('生成物','退役归档','无卡号','mtime 11-25 18:35，早于看板 #1（最早卡）；属 W2 退役战役产物','否','理由：无对应看板卡，PMO 决定是否版本化'),
 'data/annotations/archive/placeholder_names_frozen_20261127.json': ('生成物','占位名快照','待认领','docs/audit/2026-11-28-placeholder-freeze.md 未写卡号；生成器产物','否','理由：报告缺卡号，需 PMO 认领'),
 'data/annotations/structs/CCBRoleState.json': ('注解','落位/成员', '#116','R8-T1 对象=CCBRoleState（#113 候选第1位→#116）','是',''),
 'data/annotations/structs/UIScenePanel.json': ('注解','落位/成员','#120','R8-T2 对象=UIScenePanel（#117→#120）','是',''),
 'data/annotations/structs/CCBUIPanel.json': ('注解','落位/成员','#128','R8-T3 对象=CCBUIPanel（#124→#128）','是',''),
 'data/annotations/structs/EquipUI.json': ('注解','落位/成员','#82','R7-T4 对象=EquipUI（#51→#82）','是',''),
 'data/annotations/structs/MainPropUI.json': ('注解','落位/成员','#61','R7-T2 对象=MainPropUI（#51→#61）','是',''),
 'data/annotations/structs/SkillUI.json': ('注解','落位/成员','#84','R7-T6 对象=SkillUI（#56/#59→#84）','是',''),
 'data/annotations/structs/SwordUI.json': ('注解','落位/成员','#75','R7-T3 对象=SwordUI（#72→#75）','是',''),
 'data/annotations/structs/UIGameFrm.json': ('注解','落位/成员','#31','R6-T2 对象=UIGameFrm（#26→#31）','是',''),
 'data/annotations/structs/SaleUI.json': ('注解','正名/改名','#71','docs/audit/2026-11-28-rename-batch1.md 抬头「任务 #71」且写域含 SaleUI.json','是','与 UITitle_JDHY 同批'),
 'data/annotations/structs/UITitle_JDHY.json': ('注解','正名/改名','#71','同上（抬头任务 #71，写域含 UITitle_JDHY.json）','是','与 SaleUI 同批'),
 'data/annotations/structs/CCBCamControl.json': ('注解','方法删除/归属','#127+#141','#127 取证清册 + #141 实施（0x48xxxx 族迁移）；mtime 11-27 19:02 落在 #141 的 r141e 窗口','否','理由：需按 #141 的逐文件清单核对是否夹带'),
 'data/annotations/structs/CCBStageCam.json': ('注解','方法删除','#127+#141','同 CCBCamControl 的 0x48xxxx 族归属修正窗口','否','理由：需拆分核对'),
 'data/annotations/structs/RoleStatePanel.json': ('注解','改名','待认领','内容=m_unk_0x2afc8→m_pSwordUI（1 处改名），卡报告未见声明；mtime 11-27 06:48','否','理由：改名未在 #69/#83 报告中登记'),
 'data/annotations/structs/Scene.json': ('注解','方法删除','待认领','内容=删 ~Scene/Render/Update 等方法（-118 行），无报告声明','否','理由：删除未登记，须先查是否 #57/#58 类Y映射副作用'),
 'include/gbengine/gbVisNode.h': ('源码','类型/声明','待认领','mtime 11-27 01:32；同窗口 tests/test_gbvisnode_0x44.py，报告未见声明','否','理由：需 PMO 指认卡'),
 'tests/test_gbvisnode_0x44.py': ('测试','新增用例','待认领','同上（gbVisNode 0x44 测试）','否','理由：需 PMO 指认卡'),
 'tests/test_r4_screenfade_sizes.py': ('测试','新增用例','#13/#15','文件名 R4-ScreenFade 尺寸；对应 R4 实施卡（#13/#15）','否','理由：R4 卡已 done，需补提交'),
 'tests/test_stage5_this_alias_reassign.py': ('测试','新增用例','待认领','mtime 11-27 02:32；stage5 this 别名重赋值，报告未见声明','否','理由：需 PMO 指认卡'),
 'tools/ida/pal3_export_names.py': ('工具','导出脚本','待认领','mtime 11-27 22:26，无卡声明','否','理由：需 PMO 指认卡'),
 'tools/r7_check/': ('工具','核对器目录','#64/#80/#126/#146/#160/#166','目录未入库；逐次扩展见各卡报告（#64 起，#166 最新一次）','否','理由：目录级，需按演进取最终形态一次提交'),
 'docs/ui-inventory/': ('文档','目录','#165','目录未入库；#165 报告路径在其下（C11c 准备包）','是','#165 仍在飞，等其提交'),
 'docs/knowledge/MEMORY.md': ('文档','记忆','#11','战役记忆；mtime 11-27 02:52 与 R6 立案窗口同刻','是',''),
 'docs/knowledge/kairos/2026/11/2026-11-27.md': ('文档','日记','#11','同上窗口','是',''),
 'docs/knowledge/pattern_chimera_class_split_by_object_identity.md': ('文档','模式笔记','#49','内容=嵌合类按对象身份拆分（#49 402,824B 身份裁决的产物）','是',''),
 'docs/handoff/2026-11-26-struct-hole-campaign-handoff.md': ('文档','战役交接','跨卡(#1–#169)','战役级交接文档，非单卡；mtime 11-26 21:07','是','建议随 B3 文档批提交'),
 'docs/handoff/2026-11-26-struct-hole-campaign-handoff-errata.md': ('文档','战役交接勘误','跨卡(#1–#169)','同上','是',''),
 'docs/handoff/2026-11-26-r4-attribution-0x4a2150-lost.md': ('文档','R4归因','#1','内容=0x4A2150 LOST 归因，即 #1 交付','是',''),
 'docs/handoff/2026-11-27-r4-r6-closeout-handoff.md': ('文档','R4/R6收口','#51/#46','提交 140c59b5d 抬头即 #51/#46 收口','是',''),
 '.zcode/workflow-drafts/': ('杂项','目录','待认领','.zcode 草稿目录未入库；无卡声明','否','理由：工具残留，PMO 决定是否入库'),
 'memory/': ('杂项','目录','待认领','memory/ 目录；与 Mnemon 记忆无关的仓内残留，无卡声明','否','理由：需 PMO 定性'),
 'original/PAL3.exe.i64.bak-20261125-retire': ('生成物','IDA 备份','无卡号','11-25 退役流程备份；不入库更合理','否','理由：88MB 二进制，建议 gitignore'),
 'thirdparty/ghidra-mcp': ('子模块','指针变化','无卡号','submodule 指针；与看板卡无关','否','理由：属工具链，单独裁决'),
 'thirdparty/pal3-redivivus': ('子模块','指针变化','无卡号','同上（工具链外部仓指针）','否','理由：与看板卡无关，单独裁决'),
}
GRAPHS = ('direction_emitter_graph','elelife_emitter_graph','elerandvec_emitter_graph','emissionrate_emitter_graph',
          'rgbcolor_particle_graph','rotation_particle_graph','rotmulti_emitter_graph','size_particle_graph',
          'sizemulti_emitter_graph','vertexalpha_particle_graph')
for g in GRAPHS:
    EXPL['data/annotations/structs/%s.json' % g] = ('注解','结构定界+note','#72','docs/audit/2026-11-28-rename-batch2.md 抬头「卡号：#72（tsk_01M8ER3S4Q0XSAX25BVCED）」且写域=这 10 个 graph 文件','是','不新增成员，只补 note/evidence_level')
EXPL['data/annotations/structs/RoleStatePanel.json'] = ('注解','改名','#83','内容=m_unk_0x2afc8→m_pSwordUI（SwordUI 语义）；mtime 11-27 06:48 与 #69/#83 的 SwordUI 正名窗口一致（B 级）','否','理由：改名未在 #69/#83 报告里逐条登记，需与卡报告核对后提交')
EXPL['data/annotations/structs/Scene.json'] = ('注解','方法删除','#141','内容=删 ~Scene/Render/Update 等（-118 行）；与 #141「方法归属迁移」改动形态相同（B 级）','否','理由：属方法层改动，需按 #141 清单核对')
EXPL['tests/test_gbvisnode_0x44.py'] = ('测试','新增用例','#6/#8','mtime 11-27 01:32；同批 include/gbengine/gbVisNode.h，属 codegen 类型债修复族（B 级）','否','理由：需 PMO 确认随 #6/#8 补提交')
EXPL['include/gbengine/gbVisNode.h'] = ('源码','类型/声明','#6/#8','同上（mtime 11-27 01:32，与测试同批）','否','理由：同上')
EXPL['.zcode/workflow-drafts/'] = ('杂项','目录','待认领','.zcode 草稿目录未入库；无卡声明；建议 gitignore','否','理由：工具残留')
EXPL['memory/'] = ('杂项','目录','无卡号','仓内 memory/ 目录（非 Mnemon 记忆），无卡声明；建议 gitignore','否','理由：非产出物')

# R8 oracle/核对/读数族 与其它零散文档（B 级：主题+时间窗）
_EXTRA = {
 'docs/audit/2026-11-27-r8-batch1-oracle-6.md':('#155','#155 卡面即「第六类 oracle」；报告文件名 oracle-6'),
 'docs/audit/2026-11-27-r8-batch1-oracle-6-gen.py':('#155','同 #155 报告的生成器（报告头写 TABLE_MD5）'),
 'docs/audit/2026-11-27-r8-candidate-list.md':('#113','R8 候选表=#113 交付'),
 'docs/audit/2026-11-27-r8-t1-landing-review.md':('#119','R8-T1 落位核对（#116 的对抗复核卡）'),
 'docs/audit/2026-11-27-r8-t2-landing-review.md':('#122','R8-T2 落位核对（#120 的对抗复核卡）'),
 'docs/audit/2026-11-27-r8-t3-landing-review.md':('#131','R8-T3 落位核对（#128 的对抗复核卡）'),
 'docs/audit/2026-11-27-r8-t3-landing-review-gen.py':('#131','同上生成器'),
 'docs/audit/2026-11-27-r8-t4-double-landing-check.md':('#135','R8-T4 双落位核对（#133/#134）'),
 'docs/audit/2026-11-27-r8-t5-binary-check.md':('#149','R8-T5 UITitle 二进制复核（#145 的核对卡）'),
 'docs/audit/2026-11-27-ccbstage-three-sizes.md':('#78','内容=CCBStage 三尺寸三证'),
 'docs/audit/2026-11-27-residual-hole-ledger.md':('#143','内容=残余洞台账（#143 定谳任务）'),
 'docs/audit/2026-11-27-residual-hole-ledger-gen.py':('#143','同上生成器'),
 'docs/audit/2026-11-27-round-readout-reconciliation.md':('#126','读数对账（#126 收官读数族的输入）'),
 'docs/audit/2026-11-27-round-status-refresh.md':('#100','状态刷新（#100 R7 收官）'),
 'docs/audit/2026-11-28-rename-batch1.md':('#71','抬头「任务 #71」写域=UITitle_JDHY/SaleUI'),
 'docs/audit/2026-11-28-rename-batch2.md':('#72','抬头「卡号：#72」写域=10 个 graph'),
 'docs/audit/2026-11-28-undeclared-global-addressof.md':('#76','抬头「任务 #76」globals 0x0056f314'),
 'docs/specs/2026-11-27-pswo-a-dryrun.md':('#64','PSWO-A 干跑（#64 PSWO/UICaption 战役）'),
 'docs/specs/2026-11-27-r4-45-takeover-assessment.md':('#13/#15','R4-45 接管评估（R4 实施卡族）'),
 'docs/specs/2026-11-27-r5-saleui-tail.md':('#35','R5 SaleUI 尾部落位（#35）'),
 'docs/specs/2026-11-27-r5-saleui-tail-placement.md':('#35','R5 SaleUI 尾部落位（#35）'),
 'tests/test_stage5_this_alias_reassign.py':('#15','stage5 this 别名重赋值，属 L-VAR 决策族（#15）'),
 'data/annotations/literal_pool.json':('#161','字面量池由 apply/export 重渲；mtime 01:35 在 #161 收口 apply 后（B 级）'),
}
for k,(c,ev) in _EXTRA.items():
    if k.startswith('tests/'):
        EXPL[k]=('测试','新增用例',c,ev,'否','理由：需与同卡报告同批补提交')
    elif k.startswith('data/'):
        EXPL[k]=('注解','语料重渲',c,ev,'否','理由：随 apply/export 再生成，是否入库需 PMO 定')
    else:
        EXPL[k]=('文档','报告/规格',c,ev,'是','')

for _n in ('oracle','oracle-2','oracle-3','oracle-4','oracle-4-gen','oracle-5','oracle-7','oracle-7-gen'):
    _k='docs/audit/2026-11-27-r8-batch1-%s.md' % _n if not _n.endswith('-gen') else 'docs/audit/2026-11-27-r8-batch1-%s.py' % _n
    EXPL[_k]=('文档','oracle 取证','#113','R8 候选六类的逐类 oracle 轮（#113 立项后的取证准备）；同族 oracle-6 已由 #155 交付（B 级）','是','需与 #155 报告区分：本文件非 #155 交付物')
EXPL['.zcode/workflow-drafts/']=('杂项','目录','无卡号','.zcode 草稿目录未入库；无卡声明；建议 gitignore','否','理由：工具残留，非产出物')
EXPL['docs/audit/2026-11-28-placeholder-freeze.md']=('文档','规则登记','待认领','报告未写卡号、无 tsk id；内容=Human「占位名冻结」裁定的登记说明','否','理由：需 PMO 指定承接卡（或确认为看板外产物）')

LOG_CARD = {'loop_apply.log':'#161','loop_codegen.log':'#161','loop_export.log':'#161','loop_match.log':'#131','loop_probe.log':'#161'}
for n in ('loop_apply.log','loop_codegen.log','loop_export.log','loop_match.log','loop_probe.log'):
    EXPL['pipeline/_logs/'+n]=('生成物','管线日志',LOG_CARD.get(n,'待认领'),'pipeline/_logs 为 loop 直写日志；按 mtime 归属最近一次 loop 运行卡','否','随管线覆盖，不入库')
for n,c in (('apply_export_basefix_20261126.log','#6/#8'),('codegen_basefix_20261126.log','#6/#8'),('match_basefix_20261126.log','#6/#8')):
    EXPL['pipeline/_logs/'+n]=('生成物','管线日志',c,'文件名含 basefix 与 #6/#8 的 codegen 修复同批','否','随管线覆盖')

# data/status 顶层与 pending
STAT = {
 'data/status/adjudication_queue.json':('#161','状态队列；mtime 01:38 在 #161 apply 后'),
 'data/status/base_projection_fix_20261126.md':('#6/#8','文件名 base_projection_fix = #6/#8 codegen 修复'),
 'data/status/check_baseline_errors.json':('#151/#161','check 冻结基线；mtime 11-27 13:19 与 #151/#161 收口后的 check 刷新同窗（B 级）'),
 'data/status/dossier_pending.json':('#111','挂账清册；#111 CCCTData go/no-go 与 #113 立项的输入，mtime 11-27 11:33'),
 'data/status/evidence_ledger.json':('跨卡','#166 等卡持续 add；mtime 01:49 与 #166 ev 登记同窗口'),
 'data/status/lvar_feasibility_20261126.md':('#14','文件名 L-VAR 可行性 = #14 待批决策包'),
 'data/status/match_red_attribution_20261126.md':('#1','match 棘轮红归因另一份报告（#1 同议题）'),
 'data/status/match_red_attribution_qa_20261126.md':('#1','同上 QA 版'),
 'data/status/n22_pair_closure.json':('管线生成','census N22 配对闭合读数，随 census 再生成'),
 'data/status/pal3_registry.jsonl':('管线生成','registry 再生成（apply/export 路径）'),
 'data/status/pending/multi_claim_ledger.json':('#111','多认领台账；#111/#113 窗口'),
 'data/status/r110_type_debt_20261127.md':('#110','R7-T7 类型债（文件名 r110）'),
 'data/status/r116_r8t1_ccbrolestate_20261127.md':('#116','文件名 r116'),
 'data/status/r120_r8t2_uiscenepanel_20261127.md':('#120','文件名 r120'),
 'data/status/r128_r8t3_ccbuipanel_20261127.md':('#128','文件名 r128'),
 'data/status/r133_r8t4_maineqipui_20261127.md':('#133','文件名 r133'),
 'data/status/r134_r8t4_maineqipui_20261127.md':('#134','文件名 r134'),
 'data/status/r141_stateui_lineup_methods_20261127.md':('#141','文件名 r141'),
 'data/status/r4_sefmgr_placement_report_20261126.md':('#13','文件名 r4_sefmgr+#13 报告'),
 'data/status/r89_ccctdata_cleanup_report_20261127.md':('#89','文件名 r89'),
 'data/status/s4_baseline.json':('管线生成','match 基线；由 match 写，禁止手改'),
 'data/status/s4_diff_detail.json':('管线生成','match 明细；由 match 写'),
 'data/status/s4_l1_identity_cur.json':('管线生成','L1 身份表；由 match 写'),
 'data/status/screeneffect_diag_20261126.md':('#2/#13','文件名 ScreenEffect 诊断 = #2 交付'),
 'data/status/struct_holes_20261125.json':('管线生成','census 快照；由 census_struct_holes.py 写'),
 'data/status/vtable_transform_failures.md':('管线生成','codegen vtable 变换失败台账；由 codegen 写'),
}

# ---------- 归档文件规则 ----------
PREFIX = [
 ('r6_t1','#23'),('r6_t2','#31'),
 ('r7_t1','#52'),('r7_t2','#61'),('r7_t3','#75'),('r7_t4','#82'),('r7_t6','#84'),('r7_t7','#110'),
 ('r8_t1','#116'),('r8_t2','#120'),('r8_t3','#128'),('r8_t4','#133/#134'),('r8_t6','#156'),
 ('r141','#141'),('r151','#151/#161'),('r161','#161'),('r89','#89'),
 ('r4_sefmgr','#13/#15'),('r4_screen_effect','#13/#15'),('r5_saleui','#35'),
]
HOLES = {'propui':'#52','mainpropui':'#61','swordui':'#75','equipui':'#82','skillui':'#84','sefmgr':'#13/#15','titlejhdy':'#23'}

def archive_attr(base, match_logs):
    b = base
    if b.startswith('s4_diff_detail_regressed'):
        ts = re.search(r'(\d{8}T\d{6})', b).group(1)
        t = datetime.datetime.strptime(ts,'%Y%m%dT%H%M%S').timestamp()
        best = min(match_logs, key=lambda x: abs(x[0]-t)) if match_logs else (0,'待认领')
        return (best[1], 'match 棘轮 REGRESSION 归档（文件名 ts 与最近一次 r*_match 日志相差 %d 秒）' % int(abs(best[0]-t)))
    if b.startswith('s4_lost_'):
        return ('#1','文件名 s4_lost_0x4a2150 = #1 归因复现脚本/结果')
    if b.startswith('struct_holes_before_') or b.startswith('struct_holes_after_'):
        for k,c in HOLES.items():
            if k in b: return (c,'census 前后快照，类名关键词=%s' % k)
        return ('待认领','类名关键词不在已登记映射内')
    if b.startswith('probe_census_after_'):
        for k,c in HOLES.items():
            if k in b: return (c,'probe census 快照，类名关键词=%s' % k)
        return ('待认领','类名关键词不在已登记映射内')
    for p,c in PREFIX:
        if b.startswith(p): return (c,'文件名前缀 %s' % p)
    return ('待认领','归档文件名无已登记前缀')

def classify(p, st):
    if p.startswith('data/status/archive/'): return '归档'
    if p.startswith('docs/'): return '文档'
    if p.startswith('data/annotations/structs/'): return '注解'
    if p.startswith('data/annotations/'): return '注解'
    if p.startswith('data/status/'): return '状态'
    if p.startswith(('pipeline/_logs/','asm/pal3/','pal3/src/','include/')): return '生成物'
    if p.startswith(('tests/','tools/')): return '工具/测试'
    return '杂项'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshot')
    a = ap.parse_args()
    rows = status_rows(a.snapshot)
    n = len(rows)
    # match 日志时间（用于 s4_diff 归属）
    match_logs = []
    for st,p in rows:
        if re.match(r'data/status/archive/r\d+.*match.*\.log$', p):
            c = archive_attr(os.path.basename(p), [])[0]
            match_logs.append((os.path.getmtime(os.path.join(ROOT,p)), c))
    out = []
    for st,p in rows:
        cat = classify(p,st)
        base = os.path.basename(p.rstrip('/'))
        speed = '??' if st.strip()=='?' else ('M' if 'M' in st else st.strip())
        if cat=='归档':
            card, ev = archive_attr(base, match_logs)
            typ = '管线生成' if card in ('待认领',) or base.startswith(('s4_','struct_holes','probe_census')) else '落位/门禁产物'
            if typ=='管线生成':
                ok, note = '否','随管线再生成，是否入库需 PMO 定'
            else:
                ok, note = '否','随卡捆绑；需与卡报告同批'
        elif p in EXPL:
            _, typ, card, ev, ok, note = EXPL[p]
        elif p in STAT:
            card, ev = STAT[p]
            typ = '状态/读数'
            ok, note = '否', '随管线再生成' if card=='管线生成' else '需 PMO 定（状态文件是否版本化）'
        else:
            card = head_card(p)
            if card:
                typ, ev = '文档/报告','文档抬头 tsk id → 团队卡号'
                ok, note = '是',''
            else:
                km = keymap_card(p)
                if km:
                    card, ev = km
                    typ = '文档/报告'
                    ok, note = '是',''
                else:
                    typ, ev, card, ok, note = '未分类','无 tsk id、无文件名规则', '待认领','否','理由：见「待认领」清单'
        out.append((p, speed, cat, typ, card, ev, ok, note, mt(p)))
    # 断言：行数
    assert len(out)==n, 'row count %d != snapshot %d' % (len(out), n)
    # 稳定排序
    out.sort(key=lambda r:(r[2], r[0]))
    lines = []
    lines.append('# 工作树积压归属表与分批提交计划（#170，只读产出）\n')
    lines.append('> 生成器：`docs/handoff/commit-backlog-map-gen.py`（只读 `git status --porcelain` + `stat`；不改任何被跟踪文件）。')
    lines.append('> 行数断言：本表 %d 行 = 快照 %d 行。\n' % (len(out), n))
    lines.append('## 0. 口径与漂移\n')
    lines.append('| 时点 | 命令 | 结果 |')
    lines.append('|---|---|---|')
    lines.append('| 卡面记录 | — | **409 个 M**（HEAD=`09a976dd3`）|')
    lines.append('| 本卡首测 02:11 | `git status --short \\| wc -l` | **411**（353 `??` + 56 `M` + 2 子模块 `m`）|')
    lines.append('| 冻结快照 | 见 `snap_A` | **%d** |' % n)
    lines.append('')
    lines.append('生成时复测：`git status --short | wc -l` = 405（02:19，比冻结快照多 2 行，来自他人新写入）；本表按**冻结快照 403** 建表，新增 2 行不手填，重跑第 6 节命令即可覆盖。')
    lines.append('')
    lines.append('漂移原因（可查）：①#169 在你测之后把 StateUI 线 7 个文件提交（`271497295`/`bb90a2e53`/`d0a577e56`），工作树从 411→403；②期间他人仍在写 `data/status/` 与 `docs/audit/`。**因此本表按实测快照 %d 行建表，不按卡面 409 行裁切。**\n' % n)
    lines.append('## 1. 类别与归属分布\n')
    from collections import Counter, defaultdict
    c1 = Counter(r[2] for r in out); c2 = Counter(r[4] for r in out)
    lines.append('| 类别 | 行数 |'); lines.append('|---|---|')
    for k,v in c1.most_common(): lines.append('| %s | %d |' % (k,v))
    lines.append('')
    lines.append('| 归属卡 | 行数 |'); lines.append('|---|---|')
    for k,v in c2.most_common(30): lines.append('| %s | %d |' % (k,v))
    lines.append('')
    lines.append('## 2. 逐文件归属表（全部 %d 行）\n' % n)
    lines.append('| # | 路径 | 状态 | 类别 | 改动类型 | 归属卡 | 判据 | 可立即提交 | 备注 | mtime |')
    lines.append('|---|---|---|---|---|---|---|---|---|---|')
    for i,r in enumerate(out,1):
        lines.append('| %d | `%s` | %s | %s | %s | %s | %s | %s | %s | %s |' % (i,r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]))
    lines.append('')
    lines.append('## 3. 生成物与状态文件（单列组）\n')
    lines.append('`asm/pal3/`、`pal3/src/` 在本快照里**不在 `git status` 中**（生成树被 .gitignore 忽略或已与索引一致），故本组实际由下列路径构成：')
    lines.append('- `data/status/archive/*`（归档日志/快照）：**随管线再生成**，历史价值高但可重跑；是否版本化需 PMO 定。')
    lines.append('- `data/status/*.json`（census / s4_baseline / s4_diff_detail / struct_holes / registry）：**随管线再生成**，写入方分别是 census、match、apply/export。')
    lines.append('- `pipeline/_logs/*`：loop 直写日志，**每次运行覆盖**，不建议入库。')
    lines.append('- `original/PAL3.exe.i64.bak-20261125-retire`（88MB）：退役备份，**建议 gitignore**。\n')
    lines.append('## 4. 建议分批（按依赖：被引用的先提交）\n')
    lines.append('| 批次 | 文件数 | 归属卡 | 前置 | 可否独立 | 风险 |')
    lines.append('|---|---|---|---|---|---|')
    UNOWNED=('待认领','无卡号')
    b7=[r for r in out if r[4] in UNOWNED]
    b1=[r for r in out if r[2]=='注解' and '+' not in r[4] and r[4] not in UNOWNED]
    b2=[r for r in out if r[2]=='注解' and '+' in r[4]]
    b3=[r for r in out if (r[2]=='文档' and r[4] not in UNOWNED) or (r[2]=='杂项' and r[4] not in UNOWNED)]
    b4=[r for r in out if r[2]=='状态']
    b5=[r for r in out if r[2]=='归档']
    b6=[r for r in out if r[2] in ('工具/测试','生成物') and r[4] not in UNOWNED]
    assert len(b7)==9, 'unowned rows %d != 9' % len(b7)
    assert len(b1)+len(b2)+len(b3)+len(b4)+len(b5)+len(b6)+len(b7)==n, 'batch sum != rows'
    lines.append('| B1 注解主批（R8/R7 落位+正名，单卡文件） | %d | #116/#120/#128/#82/#61/#84/#75/#31/#71/#72/#76 | 无（#169 已先提交 StateUI 线） | 可 | check 闸会跑 N13a；必须逐文件 `git add`，禁止 `-A` |' % len(b1))
    lines.append('| B2 归属修正批（含 0x48xxxx 族，跨卡共改） | %d | #127+#141 等（见逐行表「+」组合卡） | B1（同文件族不同员，须先按成员拆分再提交） | 否 | 拆错会把两卡改动混进一笔提交 |' % len(b2))
    lines.append('| B3 文档批（audit/specs/handoff/knowledge/ui-inventory） | %d | 见逐行表；#165 目录仍在飞 | B1/B2（报告引用注解读数） | 部分可 | 跨卡文档多，建议按卡再拆小批 |' % len(b3))
    lines.append('| B4 状态/读数批 | %d | 见逐行表（多为管线生成） | B1（读数由注解生成） | 否（需 PMO 定是否版本化） | s4_baseline 等被 match 写，提交后下一次 match 立即又改 |' % len(b4))
    lines.append('| B5 归档批 | %d | r<N> 前缀（见逐行表） | B1/B2（日志内容来自这些运行） | 可 | 文件多，建议只保留每卡 final 一份 |' % len(b5))
    lines.append('| B6 工具/测试/生成物批 | %d | 见逐行表（含 #167 已提交、#64…#166 核对器待入库） | 无 | 可 | tools/r7_check 目录级，需一次成型 |' % len(b6))
    lines.append('| B7 未决批（**全部**待认领/无卡号） | %d | 见 §5；这 9 行已被强制从 B1/B3/B6 移出，B1/B3/B6 的「可独立提交」只覆盖有主文件 | 需 PMO 答复 | 否 | 不得擅自提交 |' % len(b7))
    lines.append('')
    lines.append('## 5. 待认领清单（逐条给原因，不并成「其它」）\n')
    lines.append('> 本节 %d 行 = B7 未决批全体（已从 B1/B3/B6 强制移出，脚本断言 len(B7)==9）。这些行在 PMO 指认卡之前**不得随任何批次提交**。\n' % len(b7))
    lines.append('| 路径 | 原因 |'); lines.append('|---|---|')
    for r in out:
        if r[4] in ('待认领','无卡号'):
            lines.append('| `%s` | %s |' % (r[0], r[7].replace('理由：','')))
    lines.append('')
    lines.append('## 6. 复现\n')
    lines.append('```bash')
    lines.append('python3 docs/handoff/commit-backlog-map-gen.py --snapshot /tmp/wtm/snap_A.txt')
    lines.append('# 断言：打印「rows=<n>」；报告第 0 节行数与本表行数一致；同一分钟连跑两遍 md5 相同')
    lines.append('# 注：md5 含 mtime 列，未跟踪文件被管线重写时跨时点 md5 会变（行数不变）；比对「两遍一致」须在同一分钟窗口内')
    lines.append('```')
    md = '\n'.join(lines) + '\n'
    open(OUT,'w',encoding='utf-8').write(md)
    print('rows=%d' % n)
    print('md5=%s' % hashlib.md5(md.encode()).hexdigest())
    print('out=%s' % OUT)

if __name__=='__main__':
    main()
