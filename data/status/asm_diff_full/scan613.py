import os, sys, json, hashlib, subprocess, collections, concurrent.futures as cf
REPO='/home/peng/workspace/PAL3Decomp'
sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/pipeline'); sys.path.insert(0,REPO+'/tools')
import probe_compile as pc
from asm_diff import parse_truth, parse_obj, compare, short, canon
OUT='/tmp/asm613'; os.makedirs(OUT,exist_ok=True)
FLAGS=['/nologo','/TP','/c','/W3','/O2','/Ob2','/Oi','/Ot','/Oy','/GF','/Gy','/GX','/GR','/MT','/Gd']
c=json.load(open(REPO+'/data/status/probe_census.json'))
oks=[r['unit'] for r in c['s2']['results'] if r['status']=='ok']
truth={os.path.splitext(f)[0] for f in os.listdir(REPO+'/data/status/asm_truth_all') if f.endswith('.json')}
units=[u for u in oks if os.path.splitext(os.path.basename(u))[0] in truth]
print('ok',len(oks),'truth_units',len(units),flush=True)
def compile_one(u):
    obj=os.path.join(OUT,'s4_%s.obj'%hashlib.md5(u.encode()).hexdigest()[:8])
    if os.path.exists(obj): return u,obj,None
    src=os.path.join(REPO,u)
    args=['/Fo'+pc.wpath(obj),pc.wpath(src)]+['/I'+pc.wpath(d) for d in pc.INCLUDE_DIRS]
    out,hard=pc.run_cl(args,timeout=300,flags=tuple(FLAGS))
    return u,obj,(hard or (None if os.path.exists(obj) else 'no_obj'))
res={}; errs={}
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    futs={ex.submit(compile_one,u):u for u in units}
    for i,f in enumerate(cf.as_completed(futs),1):
        u,obj,e=f.result(); res[u]=obj
        if e: errs[u]=e
        if i%20==0: print('compiled',i,'err',len(errs),flush=True)
json.dump({'units':res,'errors':errs},open('/tmp/asm613_compile.json','w'))
print('compile done',len(res),'errors',len(errs),flush=True)
