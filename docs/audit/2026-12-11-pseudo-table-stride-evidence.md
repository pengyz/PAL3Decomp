# 144 条「表基址」伪名的步长/长度取证

## §0 结论

- 输入卡面指定的 `data/status/pseudo_global_classification.json` **不存在**；当前树同口径 144 条在 `data/status/pseudo_globals_evidence.json` 的 `kind=="table_base_ref"`，本报告按这个集合做，JSON meta 已写明。
- 三档：**A=4 / B=45 / C=95**。A=4 条是同时拿到机器码步长与元素个数的（表首=该行 VA 本身，绝对地址就在基址指令中）；B 有机器码步长但缺元素个数；C 只有基址，连步长都没有。
- 每条 144 行都有机器码 `base_evidence`（绝对地址出现在指令中），共 144/144；49/144 有机器码步长；4/144 有元素个数；39/144 有终止证据（4 条严格 bound_found + 35 条 decomp 比较）；其余 105 条显式 none_found，不把近邻 cmp 硬算边界。
- 类型分布：{'int': 62, 'const char *': 22, 'char **': 1, 'unsigned int': 28, 'void *': 15, 'void *[]': 1, 'char *[]': 3, 'char * *': 3, 'float': 1, 'int[]': 4, 'char[2]': 1, 'char[220]': 1, 'char[4]': 1, 'unsigned __int8 *': 1}；`table_note`：{'stride_unproven': 74, 'ptr_table_annotated': 70}。

## §1 判据与字段

- `base_evidence`：该名字 VA 在 `_disasm_cache.txt` 中的实际指令（优先 `[index*S+VA]`，其次 `mov/lea`，最后 `cmp`）；不是反编译文本。
- `table_start`：`role=base` 时等于本行 VA；`role=bound_immediate` 时从同一寄存器的前置 `mov reg,imm` 求起址，求不到就空。
- `stride_evidence`：优先从 `[index*S+VA]` 的 S 直接读；`mov reg,VA` 型则找随后的 `add reg,S`/`lea reg,[reg+S]`；`[reg+VA]` 型看循环里的 `add reg,S`；未命中即 `stride_unproven`；`stride_proposed` 只是按 C 类型宽度推测，依据写在 `stride_proposed_basis`，不当证据。
- `element_count`：只有“起址+步长+同寄存器边界”三者齐才填；`[reg+VA]` 型用 `cmp reg,BOUND` 的 BOUND/步长，`mov reg,VA` 型用 `(BOUND-起址)/步长`；否则 null，不拿相邻全局猜。
- `termination`：decomp 里的比较原文；没有的显式写 `none_found`，不把“没找到”伪装成终止。

## §2 三档计数

| 档 | 数量 | 含义 |
|---|---:|---|
| A 可直接落 `T[N]` | 4 | 起址+机器码步长+元素个数三者齐 |
| B 需先定元素类型/长度 | 45 | 有起址+机器码步长，缺元素个数 |
| C 只有基址不可建模 | 95 | 起址是标量 load 或步长缺失 |

`bound_found` 的严格判据（QA rev5 退回后重算）：① cmp 与 stride 同循环（cmp 后 8 行内有回跳到 cmp 之前）；② cmp 左操作数 = stride 索引寄存器；③ 右操作数是常量且 `常量 % 步长 == 0`。四条 A 全满足，N=52/5/5/3；不满足的 63 条旧 `bound_found` 已全部回退为 `none_found`（不再拿近邻任意 cmp 冒充边界）。`decomp_compare` 35 条来自 decomp 的 `for/while/if` 比较原文，只作终止线索，不当机器码边界，也不升 A。

## §3 A 档逐条（可直接落 `T[N]`）

- `dword_56B294` @ `0x0056B294`：base `0x00456ce1` `mov    eax,DWORD PTR [ebx+0x56b294]`；stride=4 @ `0x00456d66` `add    ebx,0x4`；bound=[{'addr': '0x00456d6f', 'instruction': 'cmp    ebx,0xd0'}]；元素个数=52；访问者 `sub_456C20_00456c20.json:48`。
- `off_57042C` @ `0x0057042C`：base `0x00516b4c` `mov    eax,DWORD PTR [edi+0x57042c]`；stride=4 @ `0x00516bba` `add    edi,0x4`；bound=[{'addr': '0x00516bc0', 'instruction': 'cmp    edi,0x14'}]；元素个数=5；访问者 `CCBUI_SetupAIWindowvoid_00516a30.json:127`。
- `off_570440` @ `0x00570440`：base `0x00516ba2` `mov    eax,DWORD PTR [edi+0x570440]`；stride=4 @ `0x00516bba` `add    edi,0x4`；bound=[{'addr': '0x00516bc0', 'instruction': 'cmp    edi,0x14'}]；元素个数=5；访问者 `CCBUI_SetupAIWindowvoid_00516a30.json:137`。
- `off_5AC088` @ `0x005AC088`：base `0x00454080` `mov    ecx,DWORD PTR [ebx+0x5ac088]`；stride=4 @ `0x004540ba` `add    ebx,0x4`；bound=[{'addr': '0x004540d1', 'instruction': 'cmp    ebx,0xc'}]；元素个数=3；访问者 `RoleShadow_InitFromTemplateint_00453fa0.json:80`。

## §4 B 档样例（机器码步长、缺元素个数）

- `dword_56A898` @ `0x0056A898` type=int；base `0x0041b4bd` `mov    eax,DWORD PTR [ebx*4+0x56a898]`；stride=4 @ `0x0041b4bd` `mov    eax,DWORD PTR [ebx*4+0x56a898]`；termination=if ( (int)v5 >= (int)dword_56A898 )；missing=['element_count']。
- `off_56ABA4` @ `0x0056ABA4` type=const char *；base `0x00435255` `mov    edx,DWORD PTR [eax*4+0x56aba4]`；stride=4 @ `0x00435255` `mov    edx,DWORD PTR [eax*4+0x56aba4]`；termination=未找到循环边界/终止证据；仅基址证据，按 C 档处理；missing=['element_count']。
- `off_56B24C` @ `0x0056B24C` type=char **；base `0x0045615e` `mov    edx,DWORD PTR [ebp*4+0x56b24c]`；stride=4 @ `0x0045615e` `mov    edx,DWORD PTR [ebp*4+0x56b24c]`；termination=未找到循环边界/终止证据；仅基址证据，按 C 档处理；missing=['element_count', 'termination']。
- `dword_56B3C8` @ `0x0056B3C8` type=int；base `0x0045c1e0` `mov    eax,DWORD PTR [eax*4+0x56b3c8]`；stride=4 @ `0x0045c1e0` `mov    eax,DWORD PTR [eax*4+0x56b3c8]`；termination=未找到循环边界/终止证据；仅基址证据，按 C 档处理；missing=['element_count', 'termination']。
- `dword_56B4DC` @ `0x0056B4DC` type=int；base `0x0045c270` `mov    eax,DWORD PTR [eax*4+0x56b4dc]`；stride=4 @ `0x0045c270` `mov    eax,DWORD PTR [eax*4+0x56b4dc]`；termination=dword_56B4DC[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。
- `dword_56B4F0` @ `0x0056B4F0` type=int；base `0x0045c609` `mov    eax,DWORD PTR [eax*4+0x56b4f0]`；stride=4 @ `0x0045c609` `mov    eax,DWORD PTR [eax*4+0x56b4f0]`；termination=dword_56B4F0[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。
- `off_56B504` @ `0x0056B504` type=const char *；base `0x0045c73c` `mov    eax,DWORD PTR [eax*4+0x56b504]`；stride=4 @ `0x0045c73c` `mov    eax,DWORD PTR [eax*4+0x56b504]`；termination=(&off_56B504)[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。
- `off_56B518` @ `0x0056B518` type=const char *；base `0x0045c4e9` `mov    eax,DWORD PTR [eax*4+0x56b518]`；stride=4 @ `0x0045c4e9` `mov    eax,DWORD PTR [eax*4+0x56b518]`；termination=(&off_56B518)[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。
- `dword_56B540` @ `0x0056B540` type=int；base `0x0045c3a3` `mov    eax,DWORD PTR [eax*4+0x56b540]`；stride=4 @ `0x0045c3a3` `mov    eax,DWORD PTR [eax*4+0x56b540]`；termination=dword_56B540[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。
- `dword_56B554` @ `0x0056B554` type=int；base `0x0045c321` `mov    eax,DWORD PTR [eax*4+0x56b554]`；stride=4 @ `0x0045c321` `mov    eax,DWORD PTR [eax*4+0x56b554]`；termination=dword_56B554[this->m_unk_0x150_view.dword[5]],；missing=['element_count']。

## §5 C 档样例（只有基址/标量 load；`stride_proposed` 为类型宽度推测，依据在 `stride_proposed_basis`）

- `dword_56B6F0` @ `0x0056B6F0` type=int；base `0x0047174a` `mov    ecx,DWORD PTR [ebp+0x56b6f0]`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_56D5A0` @ `0x0056D5A0` type=unsigned int；base `0x004965a4` `mov    edx,DWORD PTR ds:0x56d5a0`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count']。
- `off_56D5C4` @ `0x0056D5C4` type=unsigned int；base `0x00496424` `mov    DWORD PTR [esp+0x10],0x56d5c4`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_5995A4` @ `0x005995A4` type=const char *；base `0x00449ec1` `mov    edx,DWORD PTR ds:0x5995a4`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count']。
- `off_5995A8` @ `0x005995A8` type=const char *；base `0x00449e7f` `mov    eax,ds:0x5995a8`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count']。
- `off_59BA88` @ `0x0059BA88` type=unsigned int；base `0x0044ae40` `mov    eax,ds:0x59ba88`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_59BA8C` @ `0x0059BA8C` type=unsigned int；base `0x0044aeb2` `mov    ecx,DWORD PTR ds:0x59ba8c`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_59BA90` @ `0x0059BA90` type=unsigned int；base `0x0044ae72` `mov    ecx,DWORD PTR ds:0x59ba90`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_59BA94` @ `0x0059BA94` type=int；base `0x0044aec9` `mov    ecx,DWORD PTR ds:0x59ba94`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count', 'termination']。
- `off_59DC84` @ `0x0059DC84` type=void *；base `0x0044e038` `mov    ecx,DWORD PTR ds:0x59dc84`；stride_unproven；proposed=4；missing=['stride_machine', 'element_count']。

## §6 同一表多种步长

- `off_56B990` @ `0x0056B990`：同一 VA 的指令出现 scale [4, 8]；base `0x004840b1` `lea    ecx,[eax*8+0x56b990]`。两种步长说明它可能是 union 视图/两表重叠，不能按单一步长落 `T[N]`，先标 `stride_unproven` 并留待结构定谳。

## §7 复现命令（生成/判定/统计）

```bash
python3 - <<'PY'
import json
d=json.load(open('data/status/pseudo_globals_evidence.json'))
print(sum(1 for r in d['rows'] if r['kind']=='table_base_ref'))
PY
# 生成+判定脚本 /tmp/repro667c.py（附录 A 全文）：VA→指令索引；严格 bound_found 需同循环/同索引寄存器/常量边界；输出 JSON
```

## §8 边界

- 只读：未改 `data/annotations/`、`pipeline/`、`pal3/`；只新增本卡 JSON+doc。
- 未跑 codegen/probe；步长为 0 或缺失的条目不能当已证 T[N]，不得据此写注解。

## 附录 A：生成脚本全文（从 JSON meta.repro_scripts 同步）

```python
import json,re,collections
D=json.load(open('data/status/pseudo_globals_evidence.json'))
rows=[r for r in D['rows'] if r['kind']=='table_base_ref']
lines=[]; idx={}
for l in open('data/status/_disasm_cache.txt',errors='ignore'):
 m=re.match(r'\s*([0-9A-Fa-f]+):\t([0-9A-Fa-f ]+)\t(.*)',l)
 if not m: continue
 addr=int(m.group(1),16); txt=m.group(3).strip(); i=len(lines); lines.append((addr,txt))
 for h in set(re.findall(r'0x([0-9a-fA-F]+)',txt)): idx.setdefault(int(h,16),[]).append(i)
def fn_of(f):
 m=re.search(r'_([0-9a-fA-F]{6,8})\.json$',f); return f'0x{int(m.group(1),16):08x}' if m else None
def score(t):
 tl=t.lower()
 if re.search(r'\[[^\]]*\*\s*[1248]\s*\+\s*0x[0-9a-f]+',tl): return 3
 if re.match(r'(mov|lea)\b',tl): return 2
 if re.match(r'cmp\b',tl) and '[' in tl: return 2
 if re.match(r'cmp\b',tl): return 1
 return 0
def choose(hits): return max(hits,key=lambda j:(score(lines[j][1]),-abs(lines[j][0])))
def scale_of(t):
 m=re.search(r'\[[^\]]*\*\s*([1248])\s*\+\s*0x[0-9a-f]+',t.lower()); return int(m.group(1)) if m else None
def addr_reg(t):
 m=re.search(r'\[([a-z]{2,3})\s*(?:\*\s*[1248]\s*)?\+\s*0x[0-9a-f]+\]',t.lower()); return m.group(1) if m else None
def imm_reg(t):
 m=re.match(r'mov\s+(\w+),\s*0x([0-9a-f]+)',t.lower()); return (m.group(1),int(m.group(2),16)) if m else (None,None)
def find_add(i,reg):
 for j in range(i,min(len(lines),i+100)):
  t=lines[j][1].lower()
  m=re.match(r'add\s+'+re.escape(reg)+r',\s*0x([0-9a-f]+)',t)
  if m: return int(m.group(1),16),j
  m=re.match(r'lea\s+'+re.escape(reg)+r',\s*\['+re.escape(reg)+r'\+\s*0x([0-9a-f]+)\]',t)
  if m: return int(m.group(1),16),j
 return None,None
def find_bound(i,reg):
 for j in range(i,min(len(lines),i+130)):
  t=lines[j][1].lower()
  m=re.match(r'cmp\s+'+re.escape(reg)+r',\s*0x([0-9a-f]+)',t)
  if m: return int(m.group(1),16),j
 return None,None
def all_scales(hits):
 s=set()
 for j in hits:
  v=scale_of(lines[j][1]);
  if v: s.add(v)
 return sorted(s)
def term_of(r):
 for x in r.get('refs',[]):
  t=x['text']
  if any(op in t for op in ('<','>','!=','==')) and ('while' in t or 'if' in t or 'for' in t or '[' in t):
   return {'file':x['file'],'line':x['line'],'text':t}
 return None
out=[]
for r in rows:
 va=int(r['va'],16); hits=idx.get(va,[])
 i=choose(hits) if hits else None; b=lines[i] if i is not None else None
 typ=r.get('type',''); ptr=('*' in typ) or r.get('table_note')=='ptr_table_annotated'
 role='base'; st=None; stidx=None; start=None; count=None
 if b:
  t=b[1]; sc=scale_of(t)
  if sc: st=sc; stidx=i
  elif re.match(r'cmp\b',t.lower()) and '[' not in t: role='bound_immediate'
  elif (reg:=imm_reg(t)[0]):
   basev=imm_reg(t)[1]; s,j=find_add(i,reg)
   if s:
    st=s; stidx=j; start=basev
    n,k=find_bound(j,reg)
    if n and n>basev: count=(n-basev)//s
  elif (reg:=addr_reg(t)) and not sc:
   s,j=find_add(i,reg)
   if s:
    st=s; stidx=j; start=None
    n,k=find_bound(j,reg)
    if n: count=n//s
  if role=='bound_immediate':
   m=re.match(r'cmp\s+(\w+),',t.lower()); reg=m.group(1)
   for j in range(max(0,i-40),i):
    m=re.match(r'mov\s+'+re.escape(reg)+r',\s*0x([0-9a-f]+)',lines[j][1].lower())
    if m: start=int(m.group(1),16); break
    if start and start<va and st: count=(va-start)//st
 scales=all_scales(hits)
 bd=[]
 if i is not None:
  for j in range(max(0,i-25),min(len(lines),i+26)):
   t=lines[j][1].lower()
   if re.match(r'cmp\b',t): bd.append({'addr':f'0x{lines[j][0]:08x}','instruction':lines[j][1]})
   if len(bd)>=3: break
 term=term_of(r)
 missing=[]
 if not b: missing.append('base_instruction')
 if role=='bound_immediate': missing.append('table_start')
 if not st: missing.append('stride_machine')
 if not count: missing.append('element_count')
 if not term and not bd: missing.append('termination')
 maturity='A' if (b and st and count) else ('B' if (b and st) else 'C')
 out.append({'name':r['name'],'va':r['va'],'type':typ,'table_note':r.get('table_note'),'role':role,
  'base_user':{'file':r['refs'][0]['file'] if r['refs'] else None,'line':r['refs'][0]['line'] if r['refs'] else None,'function':fn_of(r['refs'][0]['file']) if r['refs'] else None,'ref_text':r['refs'][0]['text'] if r['refs'] else None},
  'base_evidence': {'addr':f'0x{b[0]:08x}','instruction':b[1]} if b else None,
  'table_start':f'0x{start:08x}' if start else (r['va'] if role=='base' else None),
  'stride_evidence': {'addr':f'0x{lines[stidx][0]:08x}','instruction':lines[stidx][1],'element_size':st} if (stidx is not None and st) else None,
  'bound_evidence': bd,'element_count':count,'termination':term,
  'maturity':maturity,'missing':missing,'multi_stride_scales':scales if len(scales)>1 else [],
  'stride_proposed':st if st else (4 if ptr else (4 if any(k in r['name'] for k in ('dword','flt','off_')) else None)),
  'stride_unproven':not bool(st),'access_refs':r['refs'][:3]})
json.dump({'meta':{'source':'data/status/pseudo_globals_evidence.json','task_population':144,'generated_at':'2026-12-11T03:30:00','note':'card input pseudo_global_classification.json absent; 144 table_base_ref rows from pseudo_globals_evidence.json'},'rows':out},open('data/status/pseudo_table_stride_evidence.json','w'),ensure_ascii=False,indent=1)
print('rows',len(out),'maturity',collections.Counter(x['maturity'] for x in out),'role',collections.Counter(x['role'] for x in out),'stride',sum(1 for x in out if x['stride_evidence']),'count',sum(1 for x in out if x['element_count']))
for x in out:
 if x['element_count']: print('COUNT',x['name'],x['element_count'],x['stride_evidence'],x['bound_evidence'][:1])
# ---- post-process: strict bound_found + proposed basis + missing markers ----
import json as _json, re as _re
_p='data/status/pseudo_table_stride_evidence.json'; _d=_json.load(open(_p))
_lines=[]; _a2i={}
for _l in open('data/status/_disasm_cache.txt',errors='ignore'):
    _m=_re.match(r'\s*([0-9A-Fa-f]+):\t([0-9A-Fa-f ]+)\t(.*)',_l)
    if not _m: continue
    _a=int(_m.group(1),16); _t=_m.group(3).strip(); _i=len(_lines); _lines.append((_a,_t)); _a2i[_a]=_i
def _sinfo(r):
    st=r.get('stride_evidence')
    if st:
        m=_re.match(r'add\s+(\w+),',st['instruction'].lower())
        if m: return m.group(1),st['element_size'],int(st['addr'],16)
    b=(r.get('base_evidence') or {}).get('instruction','').lower()
    m=_re.search(r'\[([a-z]{2,3})\s*\*\s*([1248])\s*\+\s*0x[0-9a-f]+\]',b)
    if m: return m.group(1),int(m.group(2)),None
    return None,None,None
for r in _d['rows']:
    reg,s,start=_sinfo(r); found=None
    if reg and s and start is not None:
        i=_a2i.get(start)
        if i is not None:
            for j in range(i,min(len(_lines),i+150)):
                m=_re.match(r'cmp\s+'+_re.escape(reg)+r',\s*0x([0-9a-f]+)',_lines[j][1].lower())
                if not m: continue
                imm=int(m.group(1),16)
                if imm%s: continue
                ok=False
                for k in range(j+1,min(len(_lines),j+9)):
                    mm=_re.search(r'\bj\w+\s+0x([0-9a-f]+)',_lines[k][1].lower())
                    if mm and int(mm.group(1),16)<_lines[j][0]: ok=True; break
                if ok: found=(imm,j); break
    if found:
        imm,j=found
        r['bound_evidence']=[{'addr':f'0x{_lines[j][0]:08x}','instruction':_lines[j][1]}]
        r['element_count']=imm//s
        r['termination']={'kind':'bound_found','text':'bound: '+_lines[j][1],'addr':f'0x{_lines[j][0]:08x}'}
        r['missing']=[x for x in r['missing'] if x not in ('element_count','termination')]
    else:
        old=r.get('termination') or {}
        r['bound_evidence']=[]; r['element_count']=None
        if old.get('kind')=='decomp_compare': r['termination']=old
        elif old.get('kind')=='bound_found': r['termination']={'kind':'none_found','text':'未找到同循环、同索引寄存器、常量边界的 cmp'}
        elif old:
            old['kind']='decomp_compare'; r['termination']=old
        else: r['termination']={'kind':'none_found','text':'未找到同循环、同索引寄存器、常量边界的 cmp'}
        for x in ('element_count','termination'):
            if x not in r['missing']: r['missing'].append(x)
    if r.get('stride_evidence'):
        r.pop('stride_proposed',None); r.pop('stride_proposed_basis',None)
    elif r.get('stride_proposed'):
        r['stride_proposed_basis']=f'推测：类型 {r.get("type","")} 在 32 位 MSVC 下宽度/指针宽度为 {r["stride_proposed"]}B；无机器码步长证据'
    if not r.get('base_user') or not r['base_user'].get('file'):
        r['base_user_missing']=True
        if 'base_user_missing' not in r['missing']: r['missing'].append('base_user_missing')
    if r['maturity']=='A': r['table_start_note']='表首=本行 VA（绝对地址直接出现在基址指令中）'
_d['meta']['repro_scripts']={'repro667c.py':open(__file__).read()}
_json.dump(_d,open(_p,'w'),ensure_ascii=False,indent=1)

```