#!/usr/bin/env python3
"""PAL3A.pdb (MSVC PDB 2.0) self-contained exporter -> pdb_v2_export.json.

No third-party dependency. Parses the PDB2 container, TPI type records
(leaf types per CV2.0 numbering, verified on PAL3A.pdb: 20205 records,
LF_CLASS=0x1004 ... LF_METHODLIST=0x1206), module symbol streams for
S_GPROC32/S_LPROC32 and the global pub symbol stream for mangled names.

Usage:
  python3 tools/pdb/export_pdb2.py [--pdb original/PAL3A.pdb]
       [--out data/pdb/pdb_v2_export.json] [--pretty]
"""
import argparse, json, struct, sys, collections, os

PAGE = 1024
TPI_LEAF = {0x1001:'LF_MODIFIER',0x1002:'LF_POINTER',0x1003:'LF_ARRAY',
 0x1004:'LF_CLASS',0x1005:'LF_STRUCTURE',0x1006:'LF_UNION',0x1007:'LF_ENUM',
 0x1008:'LF_PROCEDURE',0x1009:'LF_MFUNCTION',0x000a:'LF_VTSHAPE',
 0x1201:'LF_ARGLIST',0x1203:'LF_FIELDLIST',0x1206:'LF_METHODLIST'}
# CV2.0 simple/base type codes -> C type name (MSVC6)
BASE_TYPES = {0x00:'none',0x01:'abs',0x02:'segment',0x03:'void',0x08:'HRESULT',
 0x10:'char',0x20:'unsigned char',0x11:'short',0x21:'unsigned short',
 0x12:'long',0x22:'unsigned long',0x13:'__int64',0x23:'unsigned __int64',
 0x30:'bool',0x31:'bool16',0x32:'bool32',0x33:'bool64',
 0x40:'float',0x41:'double',0x42:'long double',0x43:'__float128',
 0x70:'char',0x71:'wchar_t',0x72:'__int16',0x73:'unsigned __int16',
 0x74:'int',0x75:'unsigned int',0x76:'__int64',0x77:'unsigned __int64',
 0x78:'__int128',0x7a:'char16_t',0x7b:'char32_t'}
BASE_SIZE = {0x00:0,0x01:0,0x02:0,0x03:0,0x08:4,0x10:1,0x20:1,0x11:2,0x21:2,
 0x12:4,0x22:4,0x13:8,0x23:8,0x30:1,0x31:2,0x32:4,0x33:8,0x40:4,0x41:8,
 0x42:10,0x43:16,0x70:1,0x71:2,0x72:2,0x73:2,0x74:4,0x75:4,0x76:8,0x77:8,
 0x78:16,0x7a:2,0x7b:4}
FIELD_LEAF = {0x1400:'LF_BCLASS',0x1402:'LF_ENUMERATE',0x1403:'LF_INDEX',
 0x1404:'LF_MEMBER_FUNC',0x1405:'LF_MEMBER',0x1406:'LF_STMEMBER',
 0x1407:'LF_METHOD',0x1408:'LF_NESTTYPE',0x1409:'LF_VFUNCTAB',
 0x140a:'LF_FRIENDCLS',0x140b:'LF_VFUNCOFF'}

def u16(b,o): return struct.unpack_from('<H',b,o)[0]
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def i32(b,o): return struct.unpack_from('<i',b,o)[0]
def u8(b,o): return b[o]

def numeric(b,o):
    """CV numeric: u16<0x8000 -> value;0x8000|u16 -> u16;0x8001|u16 -> i8;0x8002|u16 -> u16;0x8003|u32."""
    v=u16(b,o)
    if v<0x8000: return v,o+2
    if v==0x8000: return u16(b,o+2),o+4
    if v==0x8001: return struct.unpack_from('<b',b,o+2)[0],o+3
    if v==0x8002: return u16(b,o+2),o+4
    if v==0x8003: return u32(b,o+2),o+6
    if v==0x8004: return int(struct.unpack_from('<f',b,o+2)[0]),o+6   # REAL32
    if v==0x8005: return int(struct.unpack_from('<d',b,o+2)[0]),o+10  # REAL64
    if v==0x8009: return struct.unpack_from('<Q',b,o+2)[0],o+10        # INTEGER64
    raise ValueError('bad numeric %04x'%v)

def name_at(b,o):
    n=b[o]; return b[o+1:o+1+n].decode('latin-1'), o+1+n

# ---------- container ----------
def load_streams(data):
    assert data[:18].startswith(b'Microsoft C/C++ '), 'not MSVC PDB'
    ps=u32(data,44); npages=u16(data,50); rootsz=u32(data,52)
    nroot=(rootsz+ps-1)//ps
    root_pages=[u16(data,60+2*i) for i in range(nroot)]
    root=b''.join(data[pg*ps:(pg+1)*ps] for pg in root_pages)[:rootsz]
    ns=u16(root,0); off=4
    sizes=[]
    for _ in range(ns):
        sz=u32(root,off); off+=8; sizes.append(sz)
    streams=[]
    for sz in sizes:
        npg=(sz+ps-1)//ps
        pages=[u16(root,off+2*i) for i in range(npg)]; off+=2*npg
        streams.append(b''.join(data[pg*ps:(pg+1)*ps] for pg in pages)[:sz])
    return streams

# ---------- TPI ----------
class TPI:
    def __init__(self, d):
        self.hdr={'version':u32(d,0),'header_size':u32(d,4),'type_begin':u32(d,8),
                  'type_end':u32(d,12),'record_bytes':u32(d,16),'hash_stream':u16(d,20),
                  'hash_aux':u16(d,22),'hash_key_size':u32(d,24),'num_buckets':u32(d,28)}
        off=self.hdr['header_size']; self.recs={}; idx=self.hdr['type_begin']
        end=self.hdr['header_size']+self.hdr['record_bytes']
        while off+2<=end and idx<self.hdr['type_end']:
            rl=u16(d,off); self.recs[idx]=d[off+2:off+2+rl]; off+=2+rl; idx+=1
        self.leaf={i:u16(b,0) for i,b in self.recs.items()}
        self.end_ok = (off==end and idx==self.hdr['type_end'])
        self.leaf_hist=collections.Counter(self.leaf.values())
    def render(self, typ, depth=0, seen=None):
        if typ is None: return None
        if typ<0x1000:
            return BASE_TYPES.get(typ, 'type_%04x'%typ)
        if typ not in self.recs: return 'undef_%x'%typ
        seen=seen or set()
        if typ in seen or depth>12: return 'rec_%x'%typ
        seen=seen|{typ}
        b=self.recs[typ]; lf=self.leaf[typ]
        try:
            if lf==0x1001: # modifier
                return '%s%s'%(self.mods(u16(b,6)), self.render(u32(b,2),depth+1,seen))
            if lf==0x1002: # pointer
                attr=u32(b,6)
                s=self.render(u32(b,2),depth+1,seen)
                if attr&0x0c: s+= ' *'
                else: s+=' *'
                return s
            if lf==0x1003: # array
                elem=u32(b,2); sz,_=numeric(b,10)
                return '%s[%d]'%(self.render(elem,depth+1,seen),sz)
            if lf in (0x1004,0x1005,0x1006):
                return self.cls_name(b,lf)
            if lf==0x1007:
                nm,_=name_at(b,14); return 'enum '+nm
            if lf==0x1008:
                rt=self.render(u32(b,2),depth+1,seen); al=u32(b,10)
                return '%s (__cdecl *)(...)'%rt
            if lf==0x1009:
                return 'member function of %s'%self.render(u32(b,6),depth+1,seen)
            if lf==0x1201:
                return '{arglist}'
            if lf==0x1203:
                return '{fieldlist}'
        except Exception:
            return 'parsefail_%x'%typ
        return 'leaf_%x'%lf
    def mods(self,attr):
        s=''
        if attr&0x01: s+='const '
        if attr&0x02: s+='volatile '
        if attr&0x04: s+='unaligned '
        return s
    def cls_name(self,b,lf):
        # layout verified: leaf2,count u16,prop u16,field u32,derived u32,
        # vshape u32,size numeric -> name (offset 18 body-relative)
        size,off2=numeric(b,18)
        nm,_=name_at(b,off2)
        return nm

# ---------- type record decoders ----------
def decode_class(tpi, idx):
    b=tpi.recs[idx]; lf=tpi.leaf[idx]
    count=u16(b,2); prop=u16(b,4); field=u32(b,6); derived=u32(b,10); vshape=u32(b,14)
    size,off=numeric(b,18); nm,_=name_at(b,off)
    kind={0x1004:'class',0x1005:'struct',0x1006:'union'}[lf]
    return dict(type_index=idx,kind=kind,name=nm,count=count,prop=prop,
                field=field,derived=derived,vshape=vshape,size=size,
                fwdref=(field==0 and count==0 and (prop&0x80)!=0))

def decode_enum(tpi, idx):
    b=tpi.recs[idx]
    count=u16(b,2); prop=u16(b,4); utype=u32(b,6); field=u32(b,10)
    nm,_=name_at(b,14)
    return dict(type_index=idx,name=nm,utype=utype,utype_name=tpi.render(utype),
                field=field,count=count,prop=prop)

def decode_func(tpi, idx):
    b=tpi.recs[idx]; lf=tpi.leaf[idx]
    if lf==0x1008:
        return dict(kind='procedure',rvtype=u32(b,2),calltype=u8(b,6),
                    funcattr=u8(b,7),parmcount=u16(b,8),arglist=u32(b,10))
    return dict(kind='mfunction',rvtype=u32(b,2),classtype=u32(b,6),
                thistype=u32(b,10),calltype=u8(b,14),funcattr=u8(b,15),
                parmcount=u16(b,16),arglist=u32(b,18))

CC={0:'__cdecl',1:'__cdecl',2:'__pascal',3:'__stdcall',4:'__thiscall',
    5:'__fastcall',6:'__clrcall',7:'__unknown',8:'__vectorcall',9:'__unknown9',
    10:'__unknown10',11:'__thiscall',12:'__unknown12'}

def arglist(tpi, idx):
    if not idx or idx not in tpi.recs: return []
    b=tpi.recs[idx]
    if tpi.leaf[idx]!=0x1201: return []
    n=u32(b,2); return [u32(b,6+4*i) for i in range(min(n,64))]

def param_names_from_pub(tpi):
    return {}

# ---------- member width resolution ----------
def width_of(tpi, typ, depth=0):
    """type_index -> byte width. None means "could not resolve" (never 0)."""
    if typ is None or depth > 12:
        return None
    if typ < 0x1000:
        return BASE_SIZE.get(typ)
    if typ not in tpi.recs:
        return None
    b=tpi.recs[typ]; lf=tpi.leaf[typ]
    try:
        if lf==0x1001:            # LF_MODIFIER: transparent
            return width_of(tpi,u32(b,2),depth+1)
        if lf==0x1002:            # LF_POINTER
            return 4
        if lf==0x1003:            # LF_ARRAY: size field
            sz,_=numeric(b,10)
            return sz
        if lf in (0x1004,0x1005,0x1006):  # class/struct/union: declared size
            sz,_=numeric(b,18)
            return sz
        if lf==0x1007:            # LF_ENUM: width of underlying type
            return width_of(tpi,u32(b,6),depth+1)
        if lf in (0x1008,0x1009): # procedure/mfunction used as data -> pointer
            return 4
    except Exception:
        return None
    return None

# ---------- fieldlist ----------
def parse_fieldlist(tpi, idx, stats):
    """Parse LF_FIELDLIST subrecords.

    Framing verified on PAL3A.pdb: after each subrecord a pad byte
    0xf1/0xf2/0xf3 means "advance 1/2/3 bytes" (CV LF_PADn); filler bytes are
    themselves 0xf1..0xf3. Subrecord leaves observed in this PDB:
      0x1400 LF_BCLASS  (attr u16, typind u32)
      0x1405 LF_MEMBER  (attr u16, typind u32, offset numeric, name)
      0x1406 LF_STMEMBER(attr u16, typind u32, name)
      0x1407 LF_METHOD  (attr u16, typind u32(methodlist), name)
      0x140b           (attr u16, typind u32, name)  same shape as 0x1407
      0x0403 LF_ENUMERATE (attr u16, value numeric, name)  [PDB2 numbering]
      0x1408 LF_NESTTYPE / 0x1409 LF_VFUNCTAB: pad u16 + typind u32 (+name)
    Unknown leaves are skipped 4 bytes at a time and reported, never silently
    dropped.
    """
    out=dict(members=[],statics=[],bases=[],methods=[],nested=[],vfuntab=[],unknown=[])
    if not idx or idx not in tpi.recs: return out
    b=tpi.recs[idx]
    if tpi.leaf[idx]!=0x1203: return out
    pos=2; n=len(b)
    def skip_pad(p):
        while p<n and b[p] in (0xf1,0xf2,0xf3):
            p += b[p]-0xf0
        return p
    while pos+2<=n:
        pos=skip_pad(pos)
        if pos+2>n: break
        lf=u16(b,pos)
        try:
            if lf==0x1400:
                out['bases'].append(dict(typind=u32(b,pos+4),attr=u16(b,pos+2),type=tpi.render(u32(b,pos+4))))
                pos+=10  # PDB2 LF_BCLASS carries 2 extra bytes (verified: UIStatic base8->leaf at14)
            elif lf==0x1405:
                attr=u16(b,pos+2); typ=u32(b,pos+4)
                off_,p2=numeric(b,pos+8); nm,p3=name_at(b,p2)
                out['members'].append(dict(name=nm,type_index=typ,type=tpi.render(typ),
                    size=width_of(tpi,typ),bitfield=None,
                    offset=off_,access=attr&3,attr=attr))
                pos=p3
            elif lf==0x1406:
                attr=u16(b,pos+2); typ=u32(b,pos+4); nm,p2=name_at(b,pos+8)
                out['statics'].append(dict(name=nm,type_index=typ,type=tpi.render(typ),
                    size=width_of(tpi,typ),bitfield=None,
                    access=attr&3,attr=attr)); pos=p2
            elif lf==0x0403:
                attr=u16(b,pos+2)
                val,p2=numeric(b,pos+4)
                nm,p3=name_at(b,p2)
                out.setdefault('enumerates',[]).append(dict(name=nm,value=val,attr=attr)); pos=p3
            elif lf in (0x1407,0x140b):
                attr=u16(b,pos+2); ml=u32(b,pos+4)
                # verified empirically: attr bit 0x10 (virtual) adds one u32
                # (vtable slot offset) before the name in PDB2 LF_METHOD
                nq=pos+12 if (attr&0x10) else pos+8
                nm,p2=name_at(b,nq)
                out['methods'].append(dict(type_index=ml,name=nm,attr=attr,leaf=lf,virtual=bool(attr&0x10))); pos=p2
            elif lf==0x1408:
                typ=u32(b,pos+4); nm,p2=name_at(b,pos+8)
                out['nested'].append(dict(typind=typ,type=tpi.render(typ),name=nm)); pos=p2
            elif lf==0x1409:
                out['vfuntab'].append(dict(typind=u32(b,pos+4))); pos+=8
            else:
                out['unknown'].append(dict(leaf=lf,at=pos,raw=b[pos:pos+10].hex()))
                pos+=4
        except Exception as e:
            stats['fieldlist_parse_errors']+=1
            out['unknown'].append(dict(leaf=lf,at=pos,error=str(e))); pos+=4
        pos=skip_pad(pos)
    return out

# ---------- module streams / pub ----------
def walk_symstream(dd, want_types):
    recs=[]; o=0; n=len(dd); desync=0
    while o+4<=n:
        rl=u16(dd,o); rt=u16(dd,o+2)
        if not (2<=rl and o+2+rl<=n):
            o+=2; desync+=1; continue
        if rt in want_types:
            recs.append((o,rt,dd[o+4:o+2+rl]))
            o+=2+rl
        else:
            o+=2+rl
    return recs

def collect_functions(streams, tpi):
    funcs={}
    records=0
    for si,sd in enumerate(streams):
        recs=walk_symstream(sd,{0x100a,0x100b})
        for fo,rt,b in recs:
            records+=1
            try:
                if len(b)<36: continue
                pParent,pEnd,pNext,length,dbgStart,dbgEnd,typind,off=struct.unpack_from('<8I',b,0)
                seg=u16(b,32); flags=u8(b,34); namelen=u8(b,35)
                nm=b[36:36+namelen].decode('latin-1').rstrip('\0')
            except Exception:
                continue
            key=(seg,off)
            if key in funcs: continue
            rec=dict(seg=seg,off=off,size=length,name=nm,typind=typind,
                     stream=si,flags=flags)
            if typind in tpi.recs and tpi.leaf[typind] in (0x1008,0x1009):
                f=decode_func(tpi,typind)
                rec.update(f)
                rec['return_type']=tpi.render(f['rvtype'])
                rec['parameters']=[dict(type=tpi.render(a)) for a in arglist(tpi,f['arglist'])]
                rec['calling_convention']=CC.get(f['calltype'],str(f['calltype']))
                if f['kind']=='mfunction':
                    rec['class']=tpi.render(f['classtype'])
                    rec['this_type']=tpi.render(f['thistype'])
            funcs[key]=rec
    return funcs, records

def collect_pubs(streams, dbi):
    """Global pub symbol stream (S_PUB32 type=0x1009). The stream interleaves
    other symbol groups whose framing we do not fully decode (0x0403/0x0400
    records), so scan with an anchor+resync rule: a candidate frame needs
    type==0x1009, plausible length, seg/off and a printable mangled name
    starting with '?'. Recovered 9433 unique (seg,off) records on PAL3A.pdb;
    resync step count is reported in meta for auditability."""
    symstream=dbi.get('sym_stream')
    pubs={}; resync=0
    if symstream is None or symstream>=len(streams): return pubs,resync
    sd=streams[symstream]; p=0; n=len(sd)
    while p+12<=n:
        ok=False
        if u16(sd,p+2)==0x1009:
            rl=u16(sd,p)
            if 12<=rl<=600 and p+2+rl<=n:
                b=sd[p+4:p+2+rl]
                off=u32(b,4); seg=u16(b,8); nl=b[10]
                if 1<=nl<=rl-11:
                    nm=b[11:11+nl]
                    if nm[:1]==b'?' and all(32<=c<127 for c in nm):
                        pubs[(seg,off)]=nm.rstrip(b'\0').decode('latin-1')
                        ok=True
        if ok:
            p+=2+rl
            if p%4: p+=4-(p%4)
        else:
            p+=2; resync+=1
    return pubs,resync

def dbi_header(streams):
    d=streams[3]
    # verified on PAL3A.pdb stream 3: gsStream/psStream/symStream are u32 at 12/16/20
    return dict(magic=i32(d,0),version=i32(d,4),age=i32(d,8),
                gs_stream=u32(d,12),ps_stream=u32(d,16),sym_stream=u32(d,20),
                module_size=u32(d,24),seccon_size=u32(d,28),secmap_size=u32(d,32),
                filinf_size=u32(d,36),tsmap_size=u32(d,40),dbghdr_size=u32(d,44),
                ecinfo_size=u32(d,48))

def section_table(streams, dbi):
    secs=[]
    ss=streams[8]
    for i in range(6):
        b=ss[i*40:(i+1)*40]
        if len(b)<40: break
        nm=b[:8].rstrip(b'\0').decode('latin-1')
        vsize=u32(b,8); va=u32(b,12); raw=u32(b,20)
        secs.append(dict(name=nm,virtual_size=vsize,virtual_address=va,raw_ptr=raw))
    return secs

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pdb',default='original/PAL3A.pdb')
    ap.add_argument('--out',default='data/pdb/pdb_v2_export.json')
    ap.add_argument('--pretty',action='store_true')
    a=ap.parse_args()
    data=open(a.pdb,'rb').read()
    streams=load_streams(data)
    dbi=dbi_header(streams)
    secs=section_table(streams,dbi)
    tpi=TPI(streams[2])
    stats=dict(fieldlist_parse_errors=0)
    classes=[]; enums=[]
    for idx,b in tpi.recs.items():
        lf=tpi.leaf[idx]
        if lf in (0x1004,0x1005,0x1006):
            c=decode_class(tpi,idx)
            if c['fwdref']:
                # still emit but mark; forward refs duplicated by definition records
                pass
            fl=parse_fieldlist(tpi,c['field'],stats) if c['field'] else dict(members=[],statics=[],bases=[],methods=[],nested=[],vfuntab=[],unknown=[])
            c['data_members']=fl['members']; c['static_members']=fl['statics']
            c['bases']=fl['bases']; c['methods']=fl['methods']
            c['nested_types']=fl['nested']; c['vfuntab']=fl['vfuntab']
            c['fieldlist_unknown']=fl['unknown']
            if 'enumerates' in fl: c['enumerates']=fl['enumerates']
            classes.append(c)
        elif lf==0x1007:
            e=decode_enum(tpi,idx)
            fl=parse_fieldlist(tpi,e['field'],stats) if e['field'] else {}
            e['values']=fl.get('enumerates',[])
            enums.append(e)
    # ---- width audit + referenced-type table (QA checklist: data_members size/bitfield)
    refs=set(); unresolved=[]
    for c in classes:
        for m in c.get('data_members',[]):
            refs.add(m['type_index'])
            if m.get('size') is None:
                unresolved.append(dict(cls=c['name'],member=m['name'],type_index=m['type_index'],offset=m.get('offset')))
        for m in c.get('static_members',[]):
            refs.add(m['type_index'])
    for e in enums:
        refs.add(e.get('utype'))
    types_tbl={}
    for t in sorted(x for x in refs if x):
        if t<0x1000:
            types_tbl[str(t)]=dict(leaf='base',width=BASE_SIZE.get(t))
        elif t in tpi.recs:
            types_tbl[str(t)]=dict(leaf=TPI_LEAF.get(tpi.leaf[t],'0x%x'%tpi.leaf[t]),width=width_of(tpi,t))
    unres_top=sorted(unresolved,key=lambda u:(-1 if u['offset'] is None else u['offset']))[:40]
    funcs,fn_records=collect_functions(streams,tpi)
    pubs,pub_resync=collect_pubs(streams,dbi)
    secmap={s['name']:s['virtual_address'] for s in secs}
    seclist=secs
    def rva(seg,off):
        if seg==0 or seg>len(seclist): return None
        return seclist[seg-1]['virtual_address']+off
    out_funcs=[]
    for (seg,off),f in funcs.items():
        r=rva(seg,off)
        f2={k:v for k,v in f.items() if k not in ('arglist','rvtype','thistype','classtype','parmcount')}
        f2['rva']=r
        f2['address']=('0x%06x'%r) if r else None
        f2['va']=('0x%08x'%(0x400000+r)) if r else None
        f2['mangled_name']=pubs.get((seg,off))
        f2['name']=f.get('name') or (pubs.get((seg,off)) or '').split('@@')[0]
        out_funcs.append(f2)
    out_funcs.sort(key=lambda x:(x['rva'] or 0))
    out=dict(
        meta=dict(source=a.pdb,bytes=len(data),page_size=u32(data,44),
            num_file_pages=u16(data,50),num_streams=len(streams),
            tpi=dict(tpi.hdr, records=len(tpi.recs), leaf_histogram={TPI_LEAF.get(k,'0x%x'%k):v for k,v in sorted(tpi.leaf_hist.items())},
                     walk_exact=tpi.end_ok),
            dbi=dbi, sections=secs,
            counts=dict(classes=len(classes),enums=len(enums),
                functions=len(out_funcs),function_records_seen=fn_records,
                pub_symbols=len(pubs),pub_resync_steps=pub_resync,fieldlist_parse_errors=stats['fieldlist_parse_errors'],
                unresolved_width=len(unresolved),
                unresolved_width_sample=[dict(cls=u['cls'],member=u['member'],type_index=u['type_index']) for u in unres_top][:20],
                unresolved_width_vAs=['%s::%s@%s'%(u['cls'],u['member'],u['offset']) for u in unres_top])),
        types=types_tbl,
        classes=[{k:v for k,v in c.items()} for c in classes],
        enums=enums,
        functions=out_funcs,
    )
    os.makedirs(os.path.dirname(a.out),exist_ok=True)
    json.dump(out,open(a.out,'w'),ensure_ascii=False,indent=1 if a.pretty else None)
    m=out['meta']['counts']
    print(json.dumps(m,ensure_ascii=False))
    print('tpi records',len(tpi.recs),'walk_exact',tpi.end_ok,'tpi_hist',out['meta']['tpi']['leaf_histogram'])
    return 0

if __name__=='__main__':
    sys.exit(main())
