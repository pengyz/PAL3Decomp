import json,collections,difflib,sys,os
REPO='/home/peng/workspace/PAL3Decomp'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/tools')
from asm_diff import parse_truth,norm_operand,short,canon
import gbengine_compare as gc
from byte_diff_explain import disasm
BR=set('call jmp je jne jz jnz jg jge jl jle ja jae jb jbe js jns jo jno jp jnp loop loope loopne'.split())
def cg_funcs(obj):
 out={}
 for sym,info in gc.parse_coff_obj(obj).items():
  ins=[]
  for off,mn,ops,n in disasm(info['bytes'],0):
   m=mn.lower(); o=norm_operand(ops,m).replace(' ','').replace('dwordptres:','dwordptr').replace('byteptres:','byteptr').replace('wordptres:','wordptr').replace('[0]','@ADDR').replace('+0]',']')
   if m in BR: o='@ADDR'
   ins.append((m,o))
  while ins and ins[-1][0]=='nop': ins.pop()
  for j in range(len(ins)-1,-1,-1):
   if ins[j][0] in ('ret','retn'): ins=ins[:j+1]; break
  out[sym]=ins
 return out
raw=json.load(open('/tmp/asm613_raw2.json')); man=json.load(open('/tmp/asm613_compile.json'))
detail=json.load(open(REPO+'/data/status/s4_diff_detail.json'))['units']
top=[u for n,u in sorted(((len(v),u) for u,v in detail.items() if u in raw['unit_stats']),reverse=True)[:40]]
def family(t,o,k,i,nt,nc):
    tm=t.split(' ',1)[0] if t else ''; om=o.split(' ',1)[0] if o else ''
    to=t.split(' ',1)[1] if t and ' ' in t else ''; oo=o.split(' ',1)[1] if o and ' ' in o else ''
    # prologue/frame: first 3 instrs, push/sub/and
    if i<3 and (tm in ('push','sub','and') or om in ('push','sub','and')):
        if tm in ('push','sub','and') and om in ('push','sub','and'): return 'frame_prologue'
    if tm in BR or om in BR: return 'branch_target'
    if '@ADDR' in to or '@ADDR' in oo or '[0]' in to or '[0]' in oo or 'dwordptr@ADDR' in to or 'dwordptr@ADDR' in oo: return 'address_imm'
    if re_size(to)!=re_size(oo): return 'type_width'
    if '[' in to and '[' in oo:
        dt=disp(to); do=disp(oo)
        if dt!=do: return 'struct_displacement'
        return 'regalloc_or_shape'
    if tm!=om: return 'instruction_select'
    return 'other_operand'
import re
def re_size(x):
    m=re.findall(r'byteptr|wordptr|dwordptr|qwordptr',x)
    return tuple(m)
def disp(x):
    if '[' not in x: return None
    z=x[x.find('[')+1:x.find(']')]
    return tuple(re.findall(r'[+-]?\d+',z))
groups=collections.defaultdict(list); ratios=[]
_diffset={(r['unit'],r['f']) for r in raw['rows'] if r['s']=='diff' and r['unit'] in set(top)}
for unit in top:
 truth,_=parse_truth(os.path.join(REPO,'data/status/asm_truth_all',os.path.splitext(os.path.basename(unit))[0]+'.json'))
 truth={k:[(m,o.replace(' ','').replace('+0]',']')) for m,o in v] for k,v in truth.items()}
 cg=cg_funcs(man['units'][unit]); bs={short(k):k for k in cg}; bc={}
 for k in cg: bc.setdefault(canon(k),k)
 for key,t in truth.items():
  ck=key if key in cg else bs.get(short(key)) or bc.get(canon(key))
  if not ck: continue
  c=cg[ck]
  if t==c: continue
  if (unit,key) not in _diffset: continue
  sm=difflib.SequenceMatcher(a=t,b=c,autojunk=False); eq=sum(b.size for b in sm.get_matching_blocks())/max(len(t),len(c)); ratios.append(eq)
  ops=[x for x in sm.get_opcodes() if x[0]!='equal']; tag,i1,i2,j1,j2=ops[0]
  tt=' '.join(t[i1]) if i1<len(t) else None; oo=' '.join(c[j1]) if j1<len(c) else None
  fam=family(tt,oo,'%s'%tag,i1,len(t),len(c)); groups[fam].append((unit,key,tt,oo,len(ops),eq))
for fam,v in sorted(groups.items(),key=lambda kv:-len({(x[0],x[1]) for x in kv[1]})):
 print(fam,len(v),len({(x[0],x[1]) for x in v}),'avg eq %.2f'%(sum(x[5] for x in v)/len(v)))
 for x in v[:3]: print('  ',x[0],x[1],'T:',x[2],'| O:',x[3],'ops',x[4])
print('ratios mean %.2f median %.2f'%(sum(ratios)/len(ratios),sorted(ratios)[len(ratios)//2]))
json.dump({k:[{'unit':a,'f':b,'t':c,'o':d,'nops':e,'eq':f} for a,b,c,d,e,f in v] for k,v in groups.items()},open('/tmp/asm613_families.json','w'),ensure_ascii=False)
