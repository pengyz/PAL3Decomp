#!/usr/bin/env python3
"""从当前注解树生成「非游戏逻辑排除列表」（#184，零落地）。

输入（只读）：
  data/annotations/skip_functions.json          1909 条 skip 登记
  data/annotations/domain_exclude.json          117 个类级域排除（should_skip_class 命中 112）
  data/annotations/functions.json               243 条自由函数（其中 239 条带 sig_model = free_func_sigs）
  data/status/_disasm_cache.txt                 反汇编缓存（判体形：jmp IAT / ret 桩 / 成员访问）
  original/PAL3.exe                             只用来核对 IAT 段区间（0x56a000..0x56a5d4）
输出：
  data/status/non_game_exclusions_20261202.json  三层条目 + 反向对照 + 自动化上限
用法：
  python3 tools/sot_exclusions/build_non_game_exclusions.py [--check]
  --check 只打印统计，不写文件（供复核用，与 doc 数字对账）
"""
import json, re, sys, collections, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
ANN = ROOT / 'data' / 'annotations'
CACHE = ROOT / 'data' / 'status' / '_disasm_cache.txt'
OUT = ROOT / 'data' / 'status' / 'non_game_exclusions_20261202.json'
DECIDED_AT = '2026-12-02'

CRT_REASONS = {'crt_runtime', 'crt_init', 'crt_builtin', 'std_library', 'stl_internal'}
IAT_LO, IAT_HI = 0x56a000, 0x56a5d4
# 白砚/lead 裁定：这 7 条体为 mov ecx,<全局>，是游戏自有单例访问器，从 L1 移出（968 -> 961）
SINGLETON_SEVEN = {'0x004044b0', '0x004044d0', '0x004044f0', '0x00404510',
                   '0x00404570', '0x00404590', '0x004045b0'}

import struct

EXE = ROOT / 'original' / 'PAL3.exe'


def load_imports():
    """IAT 槽 VA -> (dll, func)。自解析 PE 导入表，不依赖外部工具。"""
    d = EXE.read_bytes()
    pe = struct.unpack_from('<I', d, 0x3c)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]
    opt = pe + 24
    base = struct.unpack_from('<I', d, opt + 28)[0]
    secs = []
    so = opt + struct.unpack_from('<H', d, pe + 20)[0]
    for i in range(nsec):
        o = so + i * 40
        vs, va, rs, ra = struct.unpack_from('<IIII', d, o + 8)
        secs.append((va + base, max(vs, rs), ra))

    def rva2off(rva):
        for va, size, raw in secs:
            if va - base <= rva < va - base + size:
                return raw + (rva - (va - base))
        return None

    imp_rva, _ = struct.unpack_from('<II', d, opt + 96 + 8)
    o = rva2off(imp_rva)
    out = {}
    i = 0
    while True:
        ilt, _ts, _fc, name_rva, iat = struct.unpack_from('<IIIII', d, o + i * 20)
        if name_rva == 0:
            break
        no = rva2off(name_rva)
        dll = d[no:d.index(b'\0', no)].decode('latin1')
        t = rva2off(ilt or iat)
        j = 0
        while True:
            v = struct.unpack_from('<I', d, t + j * 4)[0]
            if v == 0:
                break
            nm = None
            if not (v & 0x80000000):
                h = rva2off(v & 0x7fffffff) + 2
                nm = d[h:d.index(b'\0', h)].decode('latin1')
            else:
                nm = '#%d' % (v & 0xffff)
            out[iat + base + j * 4] = (dll, nm)
            j += 1
        i += 1
    return out




def load_disasm():
    """addr -> [instructions]（按出现顺序，只保留首 6 条用于体形判定）。"""
    body = collections.defaultdict(list)
    pat = re.compile(r'^\s*([0-9a-fA-F]{6,8}):\t([0-9a-fA-F ]+)\t(.*)$')
    for ln in CACHE.read_text(encoding='utf-8', errors='replace').splitlines():
        m = pat.match(ln)
        if m:
            a = int(m.group(1), 16)
            if len(body[a]) < 6:
                body[a].append(m.group(3).strip())
    return body


def next_instr(body, a):
    for d in range(1, 9):
        if a + d in body:
            return body[a + d][0]
    return ''


def body_kind(body, a):
    """返回 form 证据：iat_thunk / ret_stub / member_access / unknown。"""
    first = body.get(a, [''])[0]
    if first.startswith('jmp'):
        nxt = next_instr(body, a)
        m = re.search(r'0x([0-9a-f]{6,8})', nxt)
        if m and IAT_LO <= int(m.group(1), 16) <= IAT_HI:
            return 'iat_thunk'
    seq = body.get(a, [])[:4]
    if seq and seq[0] in ('ret', 'retn') or (len(seq) == 1 and seq[0].startswith('ret')):
        return 'ret_stub'
    for ins in seq:
        if re.search(r'\[(esi|edi|ecx|edx|eax)\s*\+\s*0x', ins):
            return 'member_access'
    return 'unknown'


def load_skip_classes():
    """IDA 类名 -> should_skip_class 判定（与 codegen 同一实现，不复制规则）。"""
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
    from stages.emit_headers import should_skip_class  # noqa: E402
    ida = json.loads((ROOT / 'asm' / 'pal3' / 'ida_structs.json').read_text(encoding='utf-8'))
    return {cls: bool(should_skip_class(cls)) for cls in ida}, ida


def lib_name(name):
    return bool(re.match(r'(unknown_libname|__|_?_?[A-Za-z_]*strstream|std@@|\?\?)', name)) or name.startswith('__')


def classify_crt(va, rec, body, first_ins=None):
    """返回 (status, evidence_kind, evidence, tier)。tier 用于自动化分子/分母。"""
    nm = rec.get('name', '')
    kind = body_kind(body, va)
    first = first_ins if first_ins is not None else (body.get(va) or [''])[0]
    if lib_name(nm):
        return '已定性', 'library', f'reason={rec.get("reason")}; name={nm} 带库符号形', 'auto'
    if kind in ('iat_thunk', 'ret_stub'):
        return '已定性', 'form', f'reason={rec.get("reason")}; 体形={kind}', 'auto'
    if kind == 'member_access':
        return '待探针', 'form', f'reason={rec.get("reason")}; 体形=member_access（非纯库形），需库签名比对', 'probe'
    if not first:
        return '无法定性', 'form', '缓存无体（地址在 cache 中没有任何指令）', 'no_body'
    if re.match(r'mov\s+ecx,0x[0-9a-f]+$', first):
        return '无法定性', 'form', f'首指令={first}（mov ecx,<全局> 单例访问器形态，疑非 CRT，单列 suspect，不计入自动分子）', 'suspect'
    return '无法定性', 'form', f'首指令={first}（有体但无库符号/库形证据）', 'unknown'


def main():
    check = '--check' in sys.argv
    skip = json.loads((ANN / 'skip_functions.json').read_text(encoding='utf-8'))
    dom = json.loads((ANN / 'domain_exclude.json').read_text(encoding='utf-8'))
    funcs = json.loads((ANN / 'functions.json').read_text(encoding='utf-8'))
    body = load_disasm()

    entries = []
    # 第一层：CRT / 编译器运行时
    crt, singleton = [], []
    for key, rec in skip.items():
        if rec.get('reason') not in CRT_REASONS:
            continue
        va = int(key, 16)
        first = (body.get(va) or [''])[0]
        nm = rec.get('name', '')
        if key.lower() in SINGLETON_SEVEN:
            singleton.append({'va': key, 'name': nm, 'category': 'game_logic',
                              'evidence': f'首指令={first}', 'decided_at': DECIDED_AT,
                              'why_not_excluded': '体为 mov ecx,<全局>：全局单例访问器，游戏自有，不是 CRT'})
            continue
        status, ek, ev, tier = classify_crt(va, rec, body)
        crt.append({'va': key, 'category': 'crt_runtime', 'evidence_kind': ek,
                    'evidence': ev, 'status': status, 'tier': tier, 'decided_at': DECIDED_AT,
                    'probe_cmd': 'python3 tools/sot_exclusions/build_non_game_exclusions.py --check'})
    # 第二层：IAT 导入 thunk，按 DLL 拆 Win32/DX 与 Miles/Bink
    imports = load_imports()
    imp, miles, eng = [], [], []
    for key, rec in skip.items():
        va = int(key, 16)
        if body_kind(body, va) != 'iat_thunk':
            continue
        nxt = next_instr(body, va)
        m = re.search(r'0x([0-9a-f]{6,8})', nxt)
        slot = int(m.group(1), 16) if m else None
        dll, fn = imports.get(slot, ('?', '?'))
        row = {'va': key, 'evidence_kind': 'import', 'status': '已定性',
               'evidence': f'jmp ds:[{slot:#x}] -> {dll}!{fn}；reason={rec.get("reason")}',
               'probe_cmd': 'python3 tools/sot_exclusions/build_non_game_exclusions.py --check'}
        row['decided_at'] = DECIDED_AT
        if dll.lower() in ('mss32.dll', 'binkw32.dll'):
            row['category'] = 'miles_bink_import'
            miles.append(row)
        elif 'gbengine' in dll.lower():
            row['category'] = 'engine_import'
            eng.append(row)
        else:
            row['category'] = 'win32_import'
            imp.append(row)
    print('imports parsed:', len(imports), 'iat_thunks:', len(imp) + len(miles) + len(eng))
    by_dll = collections.Counter(d for d, _ in imports.values())
    third_party_slots = {dll: n for dll, n in by_dll.items() if dll.lower() in ('mss32.dll', 'binkw32.dll')}
    # 第三层：Miles/Bink/第三方（类级域排除；should_skip_class 命中）
    third = []
    for cls, rec in dom['classes'].items():
        third.append({'class': cls, 'category': 'third_party_class', 'evidence_kind': 'library',
                      'evidence': f'domain={rec.get("domain")}; reason={rec.get("reason")[:60]}',
                      'status': '已定性' if rec.get('domain') == 'engine-header' else '待探针',
                      'decided_at': DECIDED_AT,
                      'probe_cmd': 'python3 -c "from stages.emit_headers import should_skip_class; print(should_skip_class(\'%s\'))"' % cls})
    l3_breakdown = collections.Counter((rec.get('domain') or 'None') for rec in dom['classes'].values())
    skip_classes, ida_classes = load_skip_classes()
    hits = [c for c, v in skip_classes.items() if v]
    inline_hits = [c for c in hits if '_inline_' in c]
    noninline_hits = [c for c in hits if '_inline_' not in c]
    # 177 行全表：每行给『是否在 L3；若不在，归哪层/为什么不算非游戏逻辑』
    skip180 = []
    for cls in hits:
        if cls in dom['classes']:
            skip180.append({'class': cls, 'in_l3': True, 'layer': 'L3_third_party',
                            'reason': f'domain={dom["classes"][cls].get("domain")}'})
        else:
            if '_inline_' in cls:
                why, layer = '编译器生成的 _inline_ 展开符号（不是独立类）', 'crt/compiler'
            elif cls == 'gbMatrixStack':
                why, layer = 'gbengine.dll 导入类（imported_dll=true，只发声明、链接期符号），不是 CRT/第三方库', 'L2c_imported_dll_class'
            else:
                why, layer = '游戏/引擎自有管理器或值类型，should_skip_class 命中疑似误命中（需人工复核）', 'game_logic(误命中)'
            skip180.append({'class': cls, 'in_l3': False, 'layer': layer, 'reason': why})
    from stages.emit_headers import should_skip_class as _ssc
    miss_dom = [cls for cls in dom['classes'] if not _ssc(cls)]
    dom_not_in_ida = [cls for cls in dom['classes'] if cls not in skip_classes]
    # 自由函数声明通道（239 条带 sig_model）
    free = []
    for key, rec in funcs.items():
        if 'sig_model' in rec:
            free.append({'va': key, 'category': 'free_func_decl', 'evidence_kind': 'library',
                         'evidence': f'functions.json sig_model cc={rec["sig_model"].get("cc")}; name={rec.get("name")}',
                         'status': '已定性' if rec.get('name') else '待探针',
                         'probe_cmd': 'python3 -c "import json;print(json.load(open(\'data/annotations/functions.json\'))[\'%s\'])"' % key,
                         'decided_at': DECIDED_AT})

    # 反向对照组：从 skip 里挑「实质是游戏/引擎逻辑」的条目，证明它们不能进排除表
    reverse = []
    game_cls = re.compile(r'^(GRPinput|Actor|CCB|UIScene|RoleSystem|SceneMgr|UIPushButton|CameraCtrl|MagicUI|UIFrame\w*)::')
    pri, sec = [], []
    for key, rec in skip.items():
        nm = rec.get('name', '')
        va = int(key, 16)
        seq = body.get(va, [])
        first = seq[0] if seq else ''
        kind = body_kind(body, va)
        row = {'va': key, 'name': nm, 'category': 'game_logic',
               'evidence': f'首指令={first or "(缓存无体)"}; body_kind={kind}; skip reason={rec.get("reason")}'}
        if (game_cls.match(nm) and '_nearby_' not in nm) or nm.startswith(('UIPushButton_','SceneMgr_')) or rec.get('reason') == 'misattributed in struct, removed':
            row['why_not_excluded'] = '名字带游戏类名/来自 struct 误挂回收表 ⇒ 是游戏对象方法，排除会让该类少发射函数'
            pri.append(row)
        elif nm.startswith('SingletonThunk_') and re.match(r'mov\s+ecx,0x[0-9a-f]+', first):
            row['why_not_excluded'] = '体为 mov ecx,<全局>；引擎单例访问器（随后进该单例 ctor），不是 CRT 私有函数'
            sec.append(row)
    reverse = (pri + sec + singleton)[:12]
    rev_vas = {r['va'] for r in reverse}
    layer_vas = {e['va'] for e in crt} | {e['va'] for e in imp} | {e['va'] for e in miles} | {e['va'] for e in eng}
    ident = json.loads((ROOT / 'asm' / 'pal3' / 'function_identity.json').read_text(encoding='utf-8'))
    l3_classes = {e['class'] for e in third}
    reverse_classes = {r['name'].split('::')[0] for r in reverse if '::' in r.get('name','')}
    third_vas, l3_cov = set(), set()
    for r in ident['rows']:
        own = set(r.get('owners') or []) | ({r['ann_class']} if r.get('ann_class') else set())
        if own & l3_classes:
            third_vas.add(r['va'])
            l3_cov |= own & l3_classes
    l3_uncovered = sorted(l3_classes - l3_cov)
    l3_in_ida = sorted(l3_classes & set(ida_classes))
    l3_not_in_ida = sorted(l3_classes - set(ida_classes))
    # 两层断言：VA 级（L1+L2，真能失败）+ 类级（L3，无 VA 可展开）
    assert not (rev_vas & layer_vas), 'reverse 对照组与 L1/L2 重叠: %s' % sorted(rev_vas & layer_vas)[:5]
    assert l3_classes, 'L3 类集合为空'
    assert len(third) == 117, 'L3 数量异常: %d' % len(third)
    assert len(l3_cov) + len(l3_uncovered) == len(l3_classes), 'L3 覆盖自洽失败'
    assert not (reverse_classes & l3_classes), 'reverse 类名与 L3 类名重叠: %s' % sorted(reverse_classes & l3_classes)[:5]

    crt_cnt = collections.Counter(e['status'] for e in crt)
    tier_cnt = collections.Counter(e['tier'] for e in crt)
    auto = tier_cnt.get('auto', 0)
    denom = len(crt) - tier_cnt.get('suspect', 0)
    out = {
        'schema': 'non-game-exclusions/v1', 'decided_at': DECIDED_AT,
        'source': 'data/annotations/{skip_functions,domain_exclude,functions}.json + data/status/_disasm_cache.txt',
        'layers': {
            'L1_crt_runtime': {'criteria': 'reason∈{crt_runtime,crt_init,crt_builtin,std_library,stl_internal}；evidence=库符号形/init 段/栈检查形态', 'count': len(crt), 'status_counts': dict(crt_cnt), 'entries': crt},
            'L2_engine_import': {'criteria': '体形=jmp ds:[IAT] 且目标 DLL=GBENGINE.DLL（引擎导出虚函数）', 'count': len(eng), 'entries': eng},
            'L2_win32_import': {'criteria': '体形=jmp ds:[IAT] 且目标 DLL 为系统 DLL', 'count': len(imp), 'entries': imp},
            'L2b_miles_bink_import': {'criteria': '体形=jmp ds:[IAT] 且目标 DLL∈{mss32.dll,binkw32.dll}；DLL/函数名由 PE 导入表解析', 'count': len(miles), 'entries': miles},
            'L3_third_party': {'va_coverage': {'classes_with_va': len(l3_cov), 'classes_uncovered': l3_uncovered, 'classes_in_ida_structs': len(l3_in_ida), 'classes_not_in_ida_structs': l3_not_in_ida, 'note': 'L3 在 ida_structs 无 methods，VA 级交集不可做；门禁用类级断言'}, 'criteria': 'domain_exclude.classes；domain=engine-header 已定性，其余待探针', 'count': len(third), 'domain_counts': dict(l3_breakdown), 'entries': third},
        },
        'imported_dll_class': [{'class': 'gbMatrixStack', 'category': 'imported_dll_class', 'evidence_kind': 'import',
                                'evidence': 'pipeline/gen/stages/emit_headers.py:77 证据链 gbengine.dll 导出 ?Push@gbMatrixStack@@QAEXXZ(QAEX=成员 __thiscall)；imported_dll=true ⇒ 只发声明、链接期符号',
                                'status': '已定性', 'decided_at': DECIDED_AT}],
        'should_skip_class_177': {'total': len(hits), 'in_l3': len([c for c in hits if c in dom['classes']]),
                                  'not_in_l3': len(hits) - len([c for c in hits if c in dom['classes']]),
                                  'inline_hits': len(inline_hits), 'inline_not_in_l3': len([c for c in inline_hits if c not in dom['classes']]), 'noninline_not_in_l3': len([c for c in noninline_hits if c not in dom['classes']]),
                                  'rows': skip180},
        'domain_entries_not_skip': {'count': len(miss_dom), 'classes': miss_dom,
                                    'note': 'domain_exclude 有条目但 should_skip_class 不命中 ⇒ L3 待探针/口径差，单独列出',
                                    'not_in_ida': dom_not_in_ida },
        'imported_dll_calls': {
            'criteria': 'PE 导入表中 mss32.dll/binkw32.dll 的 IAT 槽（调用点直接 call ds:[IAT]，无 thunk 函数体）',
            'counts_by_dll': third_party_slots,
            'sample': [f'{slot:#x} -> {dll}!{fn}' for slot, (dll, fn) in list(imports.items()) if dll.lower() in ('mss32.dll', 'binkw32.dll')][:8],
            'note': '这 29 个 skip thunk 无一指向 mss32/binkw32（L2b=0）⇒ 两个音频库只能按导入表分类，不产生可排除的函数条目',
        },
        'free_func_decls': {'count': len(free), 'entries': free},
        'reverse_controls': reverse,
        'automation': {
            'crt_total': len(crt),
            'crt_decided_by_bytes_or_libmark': auto,
            'crt_needs_probe': crt_cnt.get('待探针', 0),
            'crt_undecidable': crt_cnt.get('无法定性', 0),
            'denominator_excluding_singleton_suspects': denom,
            'pct_auto': round(auto * 100.0 / max(1, denom), 1),
            'tier_counts': dict(tier_cnt),
            'permanent_manual': ['PDB 缺失的 VC6 SP 静态库私有函数（无导出名、无库标记）', 'ICF 折叠体（多类共享同一 body）', '被链接器复制进 .text 的 CRT 函数（名字/地址均不指向库）'],
        },
        'counts_vs_180': {'skip_total': len(skip), 'crt_lib_expected_968': 968, 'crt_lib_after_reverse_removal_961': len(crt), 'crt_lib_measured': len(crt),
                          'free_func_sigs_expected_239': 239, 'free_func_sigs_measured': len(free),
                          'should_skip_class_expected_177': 177, 'should_skip_class_measured_177': len(hits), 'domain_class_should_skip_hits': len(third) - len(miss_dom), 'should_skip_class_177_in_l3': len([c for c in hits if c in dom['classes']])},
    }
    print('L1', len(crt), dict(crt_cnt), 'tiers', dict(tier_cnt), 'L2eng', len(eng), 'L2sys', len(imp), 'L2b', len(miles), 'L3', len(third), 'free', len(free), 'reverse', len(reverse))
    print('third_vas', len(third_vas), 'l3_classes_with_va', len(l3_cov), 'l3_uncovered', len(l3_uncovered), 'l3_in_ida', len(l3_in_ida), 'l3_not_in_ida', len(l3_not_in_ida))
    print('177 total', len(hits), 'inL3', len([c for c in hits if c in dom['classes']]), 'notInL3', len(hits) - len([c for c in hits if c in dom['classes']]), 'domainNoSkip', len(miss_dom))
    print('auto', auto, 'pct', out['automation']['pct_auto'])
    if not check:
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        print('wrote', OUT)


if __name__ == '__main__':
    main()
