"""强检测闸（2026-11-02）——重名必被查出（用户铁律）。
三门：①same_addr 同址大小写双录 ②same_name 同(类)全同名双址
③cxx_rule C++ 铁律(类,归一名,严格签名)双址（合成物豁免）。
棘轮形：存量 grandfather 基线冻结 · 新增=硬红 · 清理后基线刷新。
用法: python3 tools/cxx_gate.py [--bootstrap]
"""
# ── stdio UTF-8 单源引导：Windows GBK 控制台 print ⚠/⇒ 即崩（UnicodeEncodeError）──
# 单源: pipeline/utf8_stdio.py · gotcha: docs/knowledge/gotcha_windows_gbk_stdio_unicode_crash.md
import os as _os8, sys as _sys8
_sys8.path.append(_os8.path.dirname(_os8.path.dirname(_os8.path.abspath(__file__))))
from pipeline.utf8_stdio import force_utf8_stdio as _force_utf8_stdio
_force_utf8_stdio()
import glob
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'data/status/cxx_gate_baseline.json'


def evaluate_cxx_gate(violations, baseline, resolved):
    errs, warns = [], []
    for k in sorted(set(violations) - set(baseline)):
        errs.append('CXX_GATE:new_violation:%s' % k)
    for k in sorted(set(baseline) & set(resolved or ())):
        warns.append('CXX_GATE:baseline_stale:%s' % k)
    return errs, warns


def collect_violations(entries):
    """entries=[{addr,class,name,sig}] → 违规键集（三门）。"""
    import re
    import importlib.util
    _sp = importlib.util.spec_from_file_location(
        'ccd', str(ROOT / 'tools' / 'cxx_collision_detector.py'))
    ccd = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ccd)
    v = set()
    by_addr = defaultdict(list)
    by_name = defaultdict(list)
    by_rule = defaultdict(list)
    for e in entries:
        by_addr[int(str(e['addr']), 16)].append(e)
        by_name[(e.get('class') or '', e.get('name'))].append(e)
        if not ccd.SYNTH.search(e.get('name') or ''):
            k = (e.get('class') or '', ccd.canon_name(e.get('name')),
                 ccd.cxx_sig_key(e.get('sig') or ''))
            by_rule[k].append(e)
    for a, es in by_addr.items():
        if len(es) > 1:
            _es_struct = [x for x in es if x.get('src') != 'functions']
            if len(_es_struct) >= 2:
                v.add('same_addr:0x%X:%s' % (a, '|'.join(sorted(x['name'] for x in _es_struct))))
    for (cls, nm), es in by_name.items():
        if len(es) > 1:
            # [2026-11-02 G2] 同名异签=合法重载 ⇒ 闸②签名感知（仅同签双址=违规）
            _sk = {ccd.cxx_sig_key(e.get('sig') or '') for e in es}
            if len(_sk) < len(es):
                v.add('same_name:%s:%s:x%d' % (cls or 'global', nm, len(es)))
    for k, es in by_rule.items():
        if len(es) > 1:
            v.add('cxx_rule:%s:%s:%s:x%d' % (k[0] or 'global', k[1], k[2], len(es)))
    return v


def load_entries():
    entries = []
    for f in glob.glob(str(ROOT / 'data/annotations/structs/*.json')):
        d = json.load(open(f, encoding='utf-8'))
        cls = d.get('name') or ''
        for addr, m in (d.get('methods') or {}).items():
            if isinstance(m, dict) and m.get('name'):
                # [N18 产物族豁免 2026-11-19] dtor 归一名槽后 ~X 多址=编译器产物族
                # (??1+??_G+多态链), flags含deleting∨declaration_only 的成员不参与
                # same_name/cxx_rule 计数 (与 check_annotations C8 豁免同律)
                _fl = m.get('flags') or []
                _plan_decl = set()
                for _nm in ('entity_decisions', 'external_exclusions'):
                    try:
                        _rows = json.load(open(ROOT / 'data' / 'annotations' / 'decompile_plan' / (_nm + '.json'), encoding='utf-8'))
                    except Exception:
                        continue
                    for _r in (_rows or []):
                        if isinstance(_r, dict) and _r.get('reason') == 'declaration_only':
                            try:
                                _plan_decl.add(int(str(_r.get('va')), 16))
                            except (ValueError, TypeError):
                                pass
                _is_decl = False
                try:
                    _is_decl = int(str(addr), 16) in _plan_decl
                except (ValueError, TypeError):
                    pass
                if 'deleting' in _fl or _is_decl:
                    continue
                import sys as _sys, os as _os
                _sys.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
                from annotation_view import sm_text as _sm_text
                entries.append({'addr': addr, 'class': cls, 'name': m['name'],
                                'sig': _sm_text(m)})  # [sig退役迁移 2026-11-17]
    # [same_addr执法域收缩 2026-11-16] functions.json(IDB状态)=apply的修正域:
    #   IDB名字滞后于注解=apply未跑的正常态, 计入same_addr=check永久FAIL→apply死锁
    #   (0x445B90四名误报实证)。same_addr执法域=structs层(注解claim=数据真值)。
    #   functions.json仍装载(其他规则消费), 仅不参与same_addr。
    # [sig 退役收尾 20261123] signature 字段已 banned 删除——迁 sig_model
    # (annotation_view.sm_text 同款, 作用条目本体——与 structs 域一致)
    import sys as _s2, os as _o2
    _s2.path.insert(0, str(ROOT / 'pipeline' / 'gen'))
    from annotation_view import sm_text as _sm_text
    for addr, m in json.load(open(ROOT / 'data/annotations/functions.json', encoding='utf-8')).items():
        if isinstance(m, dict) and m.get('name'):
            entries.append({'addr': addr, 'class': '', 'name': m['name'],
                            'sig': _sm_text(m), 'src': 'functions'})
    return entries


def main(bootstrap=False):
    v = collect_violations(load_entries())
    if bootstrap:
        BASELINE.write_text(json.dumps({'baseline': sorted(v)}, ensure_ascii=False, indent=2),
                            encoding='utf-8')
        print('基线自举: %d 违规键冻结' % len(v))
        return [], []
    b = json.load(open(BASELINE, encoding='utf-8')) if BASELINE.exists() else {'ERROR': 'baseline_missing'}
    if 'ERROR' in b:
        return ['CXX_GATE:baseline_missing (fail-loud 禁自举)'], []
    baseline = set(b.get('baseline', []))
    resolved = baseline - v
    return evaluate_cxx_gate(v, baseline, resolved)


if __name__ == '__main__':
    import sys
    if '--bootstrap' in sys.argv:
        main(bootstrap=True)
    else:
        errs, warns = main()
        print('errs=%d warns=%d' % (len(errs), len(warns)))
        for e in errs[:8]:
            print(' ', e)
        for w in warns[:4]:
            print('  warn:', w)
        # 新增违规=硬红须有出口码（2026-11-04 修：此前只打印不退出 ⇒ "硬红"无牙齿）
        sys.exit(1 if errs else 0)
