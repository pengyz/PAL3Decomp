#!/usr/bin/env python3
"""Build six-dimension diff: real PDB2 export vs PAL3A.pdb.xml vs derived pdb_export.json.

Run after tools/pdb/export_pdb2.py. Pure stdlib.

副作用纪律（#94）：
  * 默认写到 /tmp/pdb_diff.json（不碰仓库内文件）；
  * `--out PATH` 写指定路径；目标落在仓库内一律拒绝（写库只用 `--write`，二者互斥）；
  * `--write` 写回 data/status/pdb_real_vs_xml_20261129.json。
该 JSON 是**可再生派生物**（sha 随 generated_at 变），不是证据原件；原始证据是 original/PAL3A.pdb。
"""
import json, collections, xml.etree.ElementTree as ET, argparse, hashlib, os, datetime

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
    return h.hexdigest()

def xml_stats(path):
    root=ET.parse(path).getroot()
    s=dict(classes=0,members=0,statics=0,functions=0,param_funcs=0,noparam=0,
           enums=0,enum_values=0,bitfield_attr=0,return_type_attr=0)
    for el in root.iter():
        t=el.tag
        if t=='class':
            s['classes']+=1
            for ch in el:
                if ch.tag=='member':
                    if ch.get('kind')=='StaticMember': s['statics']+=1
                    elif ch.get('kind')=='Member': s['members']+=1
        elif t=='function':
            s['functions']+=1
            if any(ch.tag=='stack_variable' and ch.get('kind')=='Parameter' for ch in el):
                s['param_funcs']+=1
            else: s['noparam']+=1
            if el.get('return_type') is not None: s['return_type_attr']+=1
        elif t=='enum':
            s['enums']+=1
            s['enum_values']+=sum(1 for ch in el if ch.tag=='member')
        elif t=='member' and el.get('kind')=='StaticMember':
            pass
        if t=='member' and el.get('bitfield') is not None: s['bitfield_attr']+=1
    return s

def derived_stats(path):
    d=json.load(open(path))
    cl=d.get('classes',[]); fn=d.get('functions',[]); en=d.get('enums',[])
    def nret(key):
        return sum(1 for f in fn if f.get(key) in (None,'',[],{}))
    return dict(classes=len(cl),unique_class_names=len({c['name'] for c in cl}),
        data_members=sum(len(c.get('data_members') or []) for c in cl),
        statics=sum(len(c.get('static_members') or []) for c in cl),
        functions=len(fn),
        functions_empty_return_type=nret('return_type'),
        functions_empty_params=nret('parameters'),
        enums=len(en), enum_values=sum(len((e.get('values') or e.get('members') or [])) for e in en),
        bitfield_attr=0)

def pdb_stats(path):
    d=json.load(open(path))
    cl=[c for c in d['classes'] if not c.get('fwdref')]
    fn=d['functions']; en=d['enums']
    return dict(classes=len(cl),unique_class_names=len({c['name'] for c in cl}),
        data_members=sum(len(c.get('data_members') or []) for c in cl),
        statics=sum(len(c.get('static_members') or []) for c in cl),
        methods=sum(len(c.get('methods') or []) for c in cl),
        functions=len(fn),
        functions_empty_return_type=sum(1 for f in fn if not f.get('return_type')),
        functions_empty_params=sum(1 for f in fn if not f.get('parameters')),
        enums=len(en), enum_values=sum(len(e.get('values') or []) for e in en),
        enums_with_null_value=sum(1 for e in en for v in e.get('values') or [] if v.get('value') is None),
        bitfield_attr=0, tpi=d['meta']['tpi'],
        fieldlist_unknown=sum(len(c.get('fieldlist_unknown') or []) for c in cl),
        pub_symbols=d['meta'].get('pub_symbols'), pub_resync_steps=d['meta'].get('pub_resync_steps'))

def samples(pdb, n=24):
    """Functions where PDB carries a return type and/or parameters XML cannot show."""
    out=[]
    for f in pdb['functions']:
        if f.get('return_type') and f.get('parameters') and f.get('class'):
            out.append(dict(address=f['address'],name=f.get('name'),
                class_name=f.get('class'),mangled=f.get('mangled_name'),
                return_type=f['return_type'],
                parameters=[p.get('type') for p in f['parameters']],
                line_bytes=f.get('size')))
            if len(out)>=n: break
    return out

CANONICAL_OUT='data/status/pdb_real_vs_xml_20261129.json'

def repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    ap=argparse.ArgumentParser(description='六维 diff：真 PDB2 导出 vs PAL3A.pdb.xml vs 派生 pdb_export.json。'
        '默认写 /tmp/pdb_diff.json；--out PATH 写指定路径（仓库内路径一律拒绝；写库只用 --write）；'
        '--write 写回 '+CANONICAL_OUT+'。该 JSON 为可再生派生物（sha 随 generated_at 变），不是证据原件。')
    ap.add_argument('--pdb',default='data/pdb/pdb_v2_export.json')
    ap.add_argument('--xml',default='original/PAL3A.pdb.xml')
    ap.add_argument('--derived',default='data/pdb/pdb_export.json')
    ap.add_argument('--out',default=None,help='输出路径；默认 /tmp/pdb_diff.json；仓库内路径一律拒绝（写库请用 --write）')
    ap.add_argument('--write',action='store_true',help='写回 '+CANONICAL_OUT+'（唯一允许的“写库”方式）')
    a=ap.parse_args()
    if a.write and a.out:
        ap.error('--write 与 --out 不能同时使用（--write 固定写回 '+CANONICAL_OUT+'）')
    out=a.out or (CANONICAL_OUT if a.write else '/tmp/pdb_diff.json')
    if out is not None and not a.write:
        root=repo_root()+os.sep
        if os.path.abspath(out).startswith(root):
            ap.error('拒绝写仓库内路径 %r：复核复跑请用 --out /tmp/...，确需更新派生物请显式 --write' % out)
    pdb=json.load(open(a.pdb))
    st={'pdb':pdb_stats(a.pdb),'xml':xml_stats(a.xml),'derived':derived_stats(a.derived)}
    dims={
      'bitfield':{'pdb':'0 (TPI 20205 条中 LF_BITFIELD 计数=0)','xml':f"0 (bitfield 属性出现 {st['xml']['bitfield_attr']} 次)","derived":f"0 (导出无 bitfield 字段)"},
      'classes':{'pdb':st['pdb']['classes'],'xml':st['xml']['classes'],'derived':st['derived']['classes']},
      'data_members':{'pdb':st['pdb']['data_members'],'xml':st['xml']['members'],'derived':st['derived']['data_members']},
      'static_members':{'pdb':st['pdb']['statics'],'xml':st['xml']['statics'],'derived':st['derived']['statics']},
      'functions':{'pdb':st['pdb']['functions'],'xml':st['xml']['functions'],'derived':st['derived']['functions']},
      'return_type':{'pdb':st['pdb']['functions']-st['pdb']['functions_empty_return_type'],'xml':0,'derived':st['derived']['functions']-st['derived']['functions_empty_return_type'],
                     'note':'XML 无 return_type 属性；PDB 有返回型+参数记录。派生 JSON 的 return_type 字段为 null 表示未解析。'},
      'parameters':{'pdb':st['pdb']['functions']-st['pdb']['functions_empty_params'],'xml':st['xml']['param_funcs'],'derived':st['derived']['functions']-st['derived']['functions_empty_params'],
                     'note':'XML 的 stack_variable kind=Parameter 是参数个数来源；PDB 直接给出参数类型序列。'},
      'enums':{'pdb':st['pdb']['enums'],'xml':st['xml']['enums'],'derived':st['derived']['enums']},
      'enum_values':{'pdb':st['pdb']['enum_values'],'xml':st['xml']['enum_values'],'derived':st['derived']['enum_values'],
                     'note':f"PDB 中 {st['pdb']['enums_with_null_value']} 个枚举值的 numeric 编码为 REAL32，暂记为 null（保留原样）。"},
    }
    doc=dict(generated_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
      generated_by='tools/pdb/build_diff.py (stdlib)',
      inputs={k:dict(path=v, sha256=sha(v), bytes=os.path.getsize(v)) for k,v in
              (('pdb',a.pdb),('xml',a.xml),('derived',a.derived))},
      stats=st, dims=dims,
      pdb_parse_quality=dict(tpi_walk_exact=pdb['meta']['tpi']['walk_exact'],
        fieldlist_unknown_subrecords=st['pdb']['fieldlist_unknown'],
        fieldlist_parse_errors=pdb['meta']['counts'].get('fieldlist_parse_errors'),
        pub_symbols=pdb['meta']['counts'].get('pub_symbols'), pub_resync_steps=pdb['meta']['counts'].get('pub_resync_steps'),
        unresolved_width=pdb['meta']['counts'].get('unresolved_width'),
        data_members_with_size=sum(1 for c in pdb.get('classes',[]) for m in (c.get('data_members') or []) if m.get('size') is not None),
        types_table_entries=len(pdb.get('types') or {}),
        note='unknown/解析错误均为已记录并跳过的残量，不静默丢弃；见 raw 字段。'),
      samples_xml_missing=samples(pdb,24),
      migration_pal3a_to_pal3=dict(
        what='PDB 里的类/成员/函数签名在 PAL3A 与 PAL3 两版间可复用；地址不可直接复用（PAL3A 函数地址整体不同于 PAL3）。',
        reuse=['类名与成员名','成员偏移（与版本无关的结构布局）','成员函数签名/返回型/参数型','枚举名与枚举值'],
        redo=['函数地址：以 XML/二进制为准重新定位（本 PDB 与目标 EXE 不同版本）'],
        pub_symbols_with_mangled=st['pdb']['pub_symbols'],
        example='AStarPathFinder::FindPath int(int,int,int,int) —— 签名可迁移，地址 0x004134fd 只对 PAL3A 有效。'),
    )
    d=os.path.dirname(out)
    if d: os.makedirs(d,exist_ok=True)
    json.dump(doc,open(out,'w'),indent=2,ensure_ascii=False)
    print('wrote',out)
    for k,v in dims.items(): print(k, v if not isinstance(v,dict) else {kk:v[kk] for kk in ('pdb','xml','derived') if kk in v})
    print('samples',len(doc['samples_xml_missing']))
if __name__=='__main__': main()
