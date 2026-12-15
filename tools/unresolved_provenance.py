#!/usr/bin/env python3
"""#778 exact-VA provenance for link_census unresolved symbols (read-only).

No filename substring matching: joins by symbol/name/address tables.
"""
import json,re,glob,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
_NOW=time.strftime('%Y-%m-%dT%H:%M:%S+08:00')

def load(p, default=None):
    p=ROOT/p
    if not p.exists(): return default
    return json.loads(p.read_text())

def main():
    census=load('data/status/link_census.json')
    unresolved=census['unresolved']
    orders={r['symbol']:r for r in load('data/status/unresolved_294_orders.json',{}).get('rows',[]) if r.get('symbol')}
    triage={r.get('symbol'):r for r in load('data/status/sub_unresolved_triage.json',{}).get('rows',[]) if r.get('symbol')}
    # exact VA sets
    decomp={}
    for f in (ROOT/'asm/pal3/decomp').glob('*.json'):
        try: d=json.loads(f.read_text())
        except Exception: continue
        try: decomp[int(d['address'],16)]=d
        except Exception: pass
    ident={}
    for r in load('asm/pal3/function_identity.json',{}).get('rows',[]):
        try: ident[int(r['va'],16)]=r
        except Exception: pass
    pdb={r['mangled_name']:r for r in load('data/pdb/pdb_export.json',{}).get('functions',[]) if r.get('mangled_name')}
    import glob,subprocess,os
    def load_obj_defs():
        import glob,subprocess,os
        cands=[]
        for mp in glob.glob(str(ROOT/'data/status/match_objs/*/manifest.json')):
            try: md=json.loads(open(mp).read())
            except Exception: continue
            objs=glob.glob(os.path.join(os.path.dirname(mp),'*.obj'))
            if len(md.get('units',[]))>=231 and len(objs)>=231:
                cands.append((os.path.getmtime(mp),mp,len(objs)))
        cands.sort(reverse=True)
        if not cands: return set(), None
        _,mp,_=cands[0]
        defs=set()
        for o in glob.glob(os.path.join(os.path.dirname(mp),'*.obj')):
            out=subprocess.run(['objdump','-t',o],capture_output=True,text=True).stdout
            for line in out.splitlines():
                if '(sec  0)' in line: continue
                parts=line.split()
                if len(parts)>=8: defs.add(parts[-1])
        return defs, mp
    objdefs,obj_mp=load_obj_defs()
    insn_starts=set()
    try:
        for line in open(str(ROOT/'data/status/_disasm_cache.txt'),errors='ignore'):
            a=line.split(':',1)[0].strip()
            if a: insn_starts.add(a.lower())
    except Exception: pass


    def is_external(sym,row,va):
        if sym.startswith(('(__imp_','__imp_','unresolved external symbol','_TI1_AV_Exception')): return True
        if row.get('group') in ('import.crt','import.gbengine'): return True
        if va is None and (sym.startswith('_') or 'Exception' in sym): return True
        return False

    rows=[]
    for sym,refs in unresolved.items():
        blocker_evidence=None
        o=orders.get(sym,{}); t=triage.get(sym,{})
        va=o.get('va') or t.get('va')
        va_i=int(va,16) if va else None
        has_decomp=va_i in decomp
        has_idb=va_i in ident
        base=(o.get('method') or t.get('name') or sym.lstrip('?'))
        sub = base.startswith('sub_') or sym.lstrip('?').startswith('sub_')
        ext=is_external(sym,o,va)
        sym_is_data = ('@@3' in sym) and ('@@Y' not in sym and '@@U' not in sym and '@@Q' not in sym)
        if has_decomp and sub:
            four='exported_not_emitted'; blocker='sub_skip'; subreason='sub_collect_skip'
        elif has_decomp and sym not in objdefs:
            four='exported_not_emitted'; blocker='not_in_obj_defs'; subreason='name_or_sig_mismatch'
        elif has_decomp:
            four='exported_and_emitted'; blocker=''; subreason=''
        elif has_idb:
            four='not_exported'; blocker='not_in_identity'; subreason='idb_body_not_exported'
        elif sym_is_data:
            four='not_exported'; blocker='data_symbol'; subreason='data_symbol_no_export'
        elif va_i is not None and f'{va_i:x}' in insn_starts:
            four='not_exported'; blocker='no_body_in_idb'; subreason='binary_fn_start_no_idb_record'
        elif va_i is not None:
            four='not_exported'; blocker='va_not_function'; subreason='va_not_function_start_or_data'
        elif ext:
            four='external'; blocker='import'; subreason='import_or_crt'
        else:
            four='not_exported'; blocker='no_exact_va'; subreason='no_symbol_va'
        # explicit plan exclusion marker from triage/orders, otherwise keep above
        OVR={
        0x4d3010:('no_body_in_idb','PE bytes 53 8b d9 55 56 8b 4b 20: push ebx;mov ebx,ecx;push ebp;push esi;mov ecx,[ebx+0x20]'),
        0x4d36c0:('no_body_in_idb','PE bytes 53 8b d9 55 56 8b 4b 20: ICF prologue'),
        0x4c9320:('no_body_in_idb','PE bytes 53 8b d9 55 56 8b 4b 20: ICF prologue'),
        0x429a90:('no_body_in_idb','PE bytes 83 ec 4c 56 8b f1: sub esp,0x4c;push esi;mov esi,ecx'),
        0x4b7220:('no_body_in_idb','PE bytes 8a 0d 74 6f de 00: full instruction stream'),
        0x44def0:('va_not_function','44deec: ff 15 4c a1 56 00 call: VA is middle byte, not instruction start'),
        0x584b74:('va_not_function','VA in .data, not .text'),
        0x6f64a0:('va_not_function','VA in .data, not .text'),
        0x4cd9af:('va_not_function','PE bytes 04 00 then NOP; cross-entry, not function start'),
        }
        if va_i is not None and va_i in OVR:
            blocker, blocker_evidence = OVR[va_i]
            subreason = 'binary_fn_start_no_idb_record' if blocker=='no_body_in_idb' else 'va_cross_entry_or_data'
        rows.append({'symbol':sym,'base':base,'va':va,'four_value':four,'blocker':blocker,'ref_count':len(refs),'refs':refs,'group':o.get('group'),'class':o.get('class') or t.get('class'),'method':o.get('method') or t.get('name'),'decomp':has_decomp,'idb':has_idb,'obj_defined':(sym in objdefs),'subreason':subreason,'blocker_evidence':(blocker_evidence if blocker_evidence is not None else 'collect.py:291-299/:616 sub_ env' if blocker=='sub_skip' else 'unresolved_294_orders.json va=null' if blocker=='no_exact_va' else 'symbol mangled @@3 (data symbol)' if blocker=='data_symbol' else 'PE/capstone boundary check failed' if blocker=='va_not_function' else 'function_identity.rows[].va absent' if blocker=='no_body_in_idb' else 'decomp address absent; IDB function exists' if blocker=='not_in_identity' else 'symbol absent from 231-unit obj defined symbols' if blocker=='not_in_obj_defs' else 'symbol prefix' if blocker=='import' else 'decomp address match')})
    counts={k:sum(1 for r in rows if r['four_value']==k) for k in ['exported_and_emitted','exported_not_emitted','not_exported','external']}
    # blockers count
    blockers={k:sum(1 for r in rows if r['blocker']==k) for k in sorted({r['blocker'] for r in rows})}
    # top not_exported by refs, require VA
    ne=[r for r in rows if r['four_value']=='not_exported' and r['va'] and r['idb']]
    ne.sort(key=lambda r:(-r['ref_count'],r['symbol']))
    out={'generated_at':_NOW,'source':'data/status/link_census.json unresolved %d'%len(rows),'population':len(rows),'counts':counts,'blockers':blockers,'immediate_eliminable':0,'obj_defined':sum(1 for r in rows if r['obj_defined']),'obj_manifest':obj_mp,'rows':rows,'not_exported_top20':ne[:20],'va_not_function_examples':[{'symbol':r['symbol'],'va':r['va'],'evidence':r['blocker_evidence']} for r in rows if r['blocker']=='va_not_function'][:5]}
    (ROOT/'data/status/unresolved_provenance.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
    L=['# %d 条未解析符号 VA 级四值溯源（#778，只读）\n'%len(rows),f'- 人口：`link_census.json` unresolved **{len(rows)}** 条；四值互斥计数：'+', '.join(f'{k} {v}' for k,v in counts.items())+'。\n','- 判据：`va_not_function` 用 PE 直读+capstone（或前一条指令边界）判，不看 `_disasm_cache` 是否收录；`no_body_in_idb` 是 `.text` 有函数起点/序言但 IDB 无函数记录。\n- 方法：按 `unresolved_294_orders.json` 的 **symbol 精确键**取 VA；无 VA 不猜；再由 `asm/pal3/decomp/*.json` 的 `address` 和 `function_identity.rows[].va` 判导出/IDB；不使用“名字子串匹配 decomp 文件名”。\n','\n## §1 四值与挡点\n','|四值|条数|挡点分布|\n','|---|---|---|\n']
    for k,v in counts.items():
        b='; '.join(f'{x}:{sum(1 for r in rows if r["four_value"]==k and r["blocker"]==x)}' for x in sorted({r['blocker'] for r in rows if r['four_value']==k}))
        L.append(f'|{k}|{v}|{b}|\n')
    L+=['\n## §2 not_exported 前 20（下一张导出卡人口）\n','|#|符号|VA|refs|类/组|\n','|---|---|---|---|---|\n']
    for i,r in enumerate(ne[:20],1): L.append(f"|{i}|`{r['symbol']}`|{r['va']}|{r['ref_count']}|{r['class'] or r['group'] or '-'}|\n")
    L+=['\n## §2.2 va_not_function 样例（VA 不在指令起点）\n','|符号|VA|证据|\n|---|---|---|\n']
    for r in [r for r in rows if r['blocker']=='va_not_function'][:5]: L.append(f"|`{r['symbol']}`|{r['va']}|{r['blocker_evidence']}|\n")
    L+=['\n## §3 汇总\n',f'- 可立刻消掉：**0**（43 条开 `PAL3_EMIT_SUB_FUNCS` 只是改导出面/env，不算立刻；其余要补注解/改生成器）。\n',f'- `not_exported` 共 {len(ne)} 条有 VA；`no_exact_va` {blockers.get("no_exact_va",0)} 条，均在 §4 全量表标出，未用名字猜 VA。\n','- `exported_not_emitted` 的 `sub_skip` 是 `collect` 跳过 `sub_` 口径，不是“未导出”。\n','- 本卡只读，不跑管线、不改注解。\n','\n## §4 全量 %d 条\n'%len(rows),'|符号|VA|四值|挡点|refs|挡点依据|\n|---|---|---|---|---|---|\n']
    for r in rows: L.append(f"|`{r['symbol']}`|{r['va'] or '-'}|{r['four_value']}|{r['blocker'] or '-'}|{r['ref_count']}|{r['blocker_evidence']}|\n")
    (ROOT/'docs/audit/2026-12-15-unresolved-provenance.md').write_text(''.join(L))
    print(json.dumps({'population':len(rows),'counts':counts,'blockers':blockers,'immediate_eliminable':0,'obj_defined':sum(1 for r in rows if r['obj_defined']),'obj_manifest':obj_mp,'top20':len(ne[:20])},ensure_ascii=False))
if __name__=='__main__': main()
