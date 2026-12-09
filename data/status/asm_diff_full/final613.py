import json,re,collections
raw=json.load(open('/tmp/asm613_raw3.json')); detail=json.load(open('data/status/s4_diff_detail.json'))['units']
top=sorted(raw['unit_stats'],key=lambda u:-len(detail.get(u,[])))[:40]
full=collections.Counter(); [full.update(raw['unit_stats'][u]['stats']) for u in raw['unit_stats']]
agg=collections.Counter(); [agg.update(raw['unit_stats'][u]['stats']) for u in top]
BR=set('call jmp je jne jz jnz jg jge jl jle ja jae jb jbe js jns jo jno jp jnp loop loope loopne'.split())
def fam(r):
 t=r.get('t') or ''; o=r.get('o') or ''; i=r.get('i',99)
 tm=t.split(' ',1)[0] if t else ''; om=o.split(' ',1)[0] if o else ''
 to=t.split(' ',1)[1] if t and ' ' in t else ''; oo=o.split(' ',1)[1] if o and ' ' in o else ''
 if i<3 and (tm in ('push','sub','and') or om in ('push','sub','and')): return 'frame_prologue'
 if tm in BR or om in BR: return 'branch_target'
 if '@ADDR' in to or '@ADDR' in oo: return 'address_imm'
 if re.findall(r'byteptr|wordptr|dwordptr|qwordptr',to)!=re.findall(r'byteptr|wordptr|dwordptr|qwordptr',oo): return 'type_width_or_shape'
 if '[' in to and '[' in oo:
  if re.findall(r'[+-]?\d+',to[to.find('['):to.find(']')])!=re.findall(r'[+-]?\d+',oo[oo.find('['):oo.find(']')]): return 'struct_displacement'
  return 'regalloc_or_shape'
 if tm!=om: return 'instruction_select'
 return 'other_operand'
groups=collections.defaultdict(list)
for r in raw['rows']:
 if r['s']=='diff' and r['unit'] in set(top): groups[fam(r)].append(r)
meta={
'frame_prologue':('代码生成/栈帧分配（序言保存集、sub esp 帧大小）','部分同族，局部变量/结构尺寸不同',True),
'type_width_or_shape':('注解/局部变量宽度与操作数形状（byte/word/dword、load 形式）','部分同族，需逐成员回查',True),
'instruction_select':('代码生成指令选择/优化器','部分同层，未必同一规则',True),
'address_imm':('重定位/地址常量编码（@ADDR vs 0、绝对地址 load）','是，地址/重定位编码族',False),
'regalloc_or_shape':('寄存器分配/操作数形状','是，分配器差异',False),
'branch_target':('分支目标/跳转表/间接调用','部分，含真控制流差与标签差',True),
'struct_displacement':('栈参数位移/签名/结构布局','是，调用约定/布局族',True),
'other_operand':('立即数/寄存器常量','否，混合型',False),
}
order=sorted(groups,key=lambda k:-len(groups[k]))
famrows=[]
for k in order:
 root,same,struct=meta[k]
 famrows.append({'rank':len(famrows)+1,'pattern':k,'funcs':len(groups[k]),'root_layer':root,'same_root':same,'structural':struct,
  'reps':[{'unit':r['unit'],'function':r['f'],'truth':r.get('t'),'ours':r.get('o')} for r in groups[k][:3]]})
out={'generated_at':'2026-12-09T16:25:00+08:00','generated_by':'/tmp/scan613.py + /tmp/analyze613c.py + /tmp/final613.py',
'population':{'probe_ok':224,'truth_units_with_functions':187,'truth_units_valid_after_gate':185,'compiled_units':218,'truth_bad_functions':len(raw['bad_truth']),'truth_bad_list':raw['bad_truth'],'compiled_units_without_truth':31,'compile_fail':{'pal3/src/Combat/CCBCamControl.cpp':'C1001/no_obj'}},
'full_scan':{'units':len(raw['unit_stats']),'truth_functions':sum(full.values()),**dict(full)},
'top40':{'selection':'按 s4_diff_detail[unit] 行数降序，仅在真值门槛后的185单元内取前40','units':top,'l1_partial_rows':sum(len(detail.get(u,[])) for u in top),'truth_functions':sum(agg.values()),'buckets':dict(agg)},
'top8':famrows,
'estimate':{'sample_rows_share':'%d/1962=%.1f%%'%(sum(len(detail.get(u,[])) for u in top),100*sum(len(detail.get(u,[])) for u in top)/1962),'sample_diff_share':'%d/%d=%.1f%%'%(sum(len(v) for v in groups.values()),full['diff'],100*sum(len(v) for v in groups.values())/full['diff']),'structural_funcs':sum(len(v) for k,v in groups.items() if meta[k][2]),'noise_candidate_funcs':sum(len(v) for k,v in groups.items() if not meta[k][2]),'confidence':'样本按 diff 量降序、CCBRoleState 占多数，不能线性外推到全库1962 partial；对样本高置信，对全库中低。'}}
json.dump(out,open('data/status/asm_diff_full/summary_20261209.json','w'),ensure_ascii=False,indent=1)
print(out['full_scan']); print(out['top40']['buckets'],out['top40']['l1_partial_rows']); print([(f['pattern'],f['funcs']) for f in famrows]); print('sum',sum(f['funcs'] for f in famrows),out['estimate'])
