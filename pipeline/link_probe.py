#!/usr/bin/env python3
"""Link-layer probe census for PAL3 decompilation (verification ladder step 3).

S1/S2 prove each unit compiles standalone (/c). This probe adds the LINK
layer: compile every S2-passing .cpp to .obj, then hand them all to the
bundled MSVC6 LINK.EXE together with the platform libs, and classify the
fallout:

  LNK2005 (duplicate symbol)          -> ODR violations across TUs
  LNK2001/LNK2019 (unresolved extern) -> missing definitions (CRT boundary,
                                         extern mismatch, undefined globals)
  LNK1104 / others                    -> environment/toolchain issues

Linking is NOT expected to succeed yet; the census turns "does the whole
program link" from a holistic unknown into a monotone metric (unresolved
count, duplicate count) that shrinks as annotations/codegen converge.

Usage:  python3 pipeline/link_probe.py [--limit N] [--keep-objs]
Output: data/status/link_census.json (+ human summary on stdout)
"""
# ── stdio UTF-8 单源引导：Windows GBK 控制台 print ⚠/⇒ 即崩（UnicodeEncodeError）──
# 单源: pipeline/utf8_stdio.py · gotcha: docs/knowledge/gotcha_windows_gbk_stdio_unicode_crash.md
import os as _os8, sys as _sys8
_sys8.path.append(_os8.path.dirname(_os8.path.dirname(_os8.path.abspath(__file__))))
from pipeline.utf8_stdio import force_utf8_stdio as _force_utf8_stdio
_force_utf8_stdio()

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).parent.parent
sys.path.insert(0, str(REPO / 'pipeline'))

import probe_compile as pc  # noqa: E402  (run_cl, INCLUDE_DIRS, wpath, OBJ_DIR, NATIVE_WIN)

CENSUS = REPO / 'data' / 'status' / 'probe_census.json'
OUT_JSON = REPO / 'data' / 'status' / 'link_census.json'
LINK_EXE = REPO / 'tools' / 'compilers' / 'msvc6.0' / 'Bin' / 'LINK.EXE'
LIB_DIRS = [
    REPO / 'tools' / 'compilers' / 'msvc6.0' / 'Lib',
    REPO / 'tools' / 'vc6' / 'Lib',
    REPO / 'lib',
]
# Platform libs the game imports (kernel/user/gdi/winmm...); CRT comes from
# the vc6 Lib dir via the linker's default lookup.
# [batch-link-imp] original/PAL3.exe also imports ADVAPI32.DLL (Reg*),
# DINPUT8.DLL (DirectInput8Create), BINKW32.DLL (Bink*), and calls
# D3DXVec3Normalize (d3dx9.lib) — link those import libs so the import
# symbols resolve exactly as in the original binary.
PLATFORM_LIBS = [
    'kernel32.lib', 'user32.lib', 'gdi32.lib', 'winmm.lib',
    'advapi32.lib', 'dinput8.lib', 'd3dx9.lib', 'binkw32.lib',
]
# [2026-12-06 #506] 游戏链接的 gbengine.dll 导入库。原版 PAL3.exe 的
# `call ds:__imp_...` 全部由它提供；不链接它，导入面一律误报 unresolved。
# [loss-link] 生产链接一律使用由 pipeline/gbengine_strict_lib.py 生成的
# 严格导入库（把冲突符号的短导入成员标为 IMPORT_DATA，只暴露 __imp_，
# 不再定义与本地源码冲突的 thunk）。旧 stock 导入库会直接报 LNK2005，
# 绝不再用 /FORCE:MULTIPLE 掩盖，也不做默认回退。

LNK_RE = re.compile(r'^(?P<where>.+?)\s*:\s*(?P<fatal>fatal )?error (?P<code>LNK\d+):\s*(?P<msg>.*)$')
LNK_WARN_RE = re.compile(r'^(?P<where>.+?)\s*:\s*warning (?P<code>LNK\d+):\s*(?P<msg>.*)$')


def ensure_strict_implib():
    """Build/reuse the IMPORT_DATA-patched gbengine import library."""
    import gbengine_strict_lib
    return gbengine_strict_lib.ensure_strict_lib()


def run_link(obj_paths, out_exe, gbengine_lib=None):
    cmd = [str(LINK_EXE)] if pc.NATIVE_WIN else ['wine', pc.wpath(str(LINK_EXE))]
    # [ICF 2026-11-17 对抗复核P1-3] /OPT:ICF + /OPT:NOREF 对齐 MSVC6 release 语义:
    #   折叠载体自由符号(atexit别名空体)与空虚成员依赖 ICF 按字节等价折叠一址——
    #   163站 atexit push 立即数与虚表槽同址性全部押注于此。缺 ICF = 别名落址
    #   任意 → push 立即数全偏(字节匹配断裂, 无任何报错信号=静默)。原版
    #   PAL3.exe 为 release 构建(/Gy+ICF), 语义必须复刻。/INCREMENTAL:NO 由
    #   /OPT:ICF 隐含(增量链接与折叠互斥)。
    # [ev_0439 / ev_0440, loss-link] Original PAL3.exe has both local
    # definitions and GBENGINE.DLL imports for gbLightObj dtor (0x423880,
    # IAT 0x56a200) and gbChain1DNode dtor (0x4b70b0, IAT 0x56a3b4).  A stock
    # import-lib member defines both the plain thunk and __imp_, so strict
    # LINK fails LNK2005.  The strict import library converts those members to
    # IMPORT_DATA (only __imp_) — never hide the collision with /FORCE:MULTIPLE.
    args = ['/nologo', '/OUT:' + pc.wpath(out_exe), '/SUBSYSTEM:WINDOWS',
            '/MACHINE:I386', '/OPT:ICF', '/OPT:NOREF']
    for lib in PLATFORM_LIBS:
        args.append('/DEFAULTLIB:' + lib)
    if not os.environ.get('PAL3_LINK_NO_GBENGINE'):
        lib = ensure_strict_implib() if gbengine_lib is None else Path(gbengine_lib)
        args.append(pc.wpath(str(lib)))
    for d in LIB_DIRS:
        args.append('/LIBPATH:' + pc.wpath(str(d)))
    args += [pc.wpath(p) for p in obj_paths]
    try:
        proc = subprocess.run(cmd + args, capture_output=True, text=True,
                              errors='replace', timeout=600, cwd=str(REPO))
        return proc.stdout + '\n' + proc.stderr
    except OSError as e:
        return 'link spawn failed: %s' % e


def _norm_sym(sym):
    """symbol 统一成 mangled 名：LNK 消息常为 `"void f(void)" (?f@@YAXXZ)`。"""
    m = re.search(r'\((\?[^()]*)\)\s*$', sym)
    return m.group(1) if m else sym


def _duplicate_parts(msg):
    """Parse 'symbol already defined in other' LNK2005/LNK4006 payload."""
    msg = msg.replace('; second definition ignored', '').strip()
    m = re.match(r'^(?P<sym>.+?)\s+already defined in\s+(?P<other>.+)$', msg)
    if not m:
        return _norm_sym(msg.strip()), ''
    sym = _norm_sym(m.group('sym').strip().strip('"'))
    return sym, m.group('other').strip().strip('"')

def parse_link_output(text):
    """Return (by_code, unresolved_symbols, duplicates, lib_overrides).

    unresolved_symbols: symbol -> set of 'where' strings that reference it
    duplicates:         symbol -> list of 'where' strings that define it
    lib_overrides:      symbol -> [lib_where, local_where] for import-lib vs
                        local definitions.  These are NOT tree-internal ODR
                        violations: the import lib exports a symbol the tree
                        also defines; report them separately so the duplicate
                        ratchet keeps measuring only same-tree collisions.
    """
    by_code = Counter()
    unresolved = defaultdict(set)
    duplicates = defaultdict(list)
    lib_overrides = defaultdict(list)
    for line in text.splitlines():
        m = LNK_RE.match(line.strip())
        warn = False
        if not m:
            m = LNK_WARN_RE.match(line.strip())
            warn = bool(m)
        if not m:
            continue
        code, msg, where = m.group('code'), m.group('msg'), m.group('where')
        if not warn:
            by_code[code] += 1
        if code == 'LNK2001' or code == 'LNK2019':
            sm = re.search(r'"?(?P<sym>[^"]+)"?(?: referenced in function "?(?P<fn>[^"]+)"?)?$',
                           msg)
            sym = sm.group('sym').strip() if sm else msg.strip()
            sym = _norm_sym(sym)
            unresolved[sym].add(where)
        elif code in ('LNK2005', 'LNK4006'):
            sym, other = _duplicate_parts(msg)
            if '.lib(' in where or '.lib(' in other:
                lib_overrides[sym].append(where or other)
            else:
                duplicates[sym].append(other or where)
    return by_code, unresolved, duplicates, lib_overrides


HARD_LINK_CODES = ('LNK2005', 'LNK1169')


def hard_errors(summary):
    """Errors that can never be excused by --rebaseline or a /FORCE flag.

    A strict link must be clean of LNK2005/LNK1169, and any remaining
    import-lib/local collision is the same defect presented as a parsed
    lib_overrides bucket.  The old /FORCE path turned these into LNK4006
    warnings and let the census look green; that escape is gone.
    """
    reasons = []
    err = summary.get('errors_by_code') or {}
    for code in HARD_LINK_CODES:
        n = int(err.get(code) or 0)
        if n:
            reasons.append('unhandled linker error %s: %d (LNK2005/LNK1169 must be fixed; --rebaseline cannot bypass)'
                           % (code, n))
    ov = summary.get('lib_overrides') or {}
    n_ov = len(ov) if isinstance(ov, dict) else int(ov or 0)
    if n_ov:
        reasons.append('import-lib overrides (LNK2005/LNK4006): %d present '
                       '(import-lib/local conflicts are hard errors; no /FORCE escape)' % n_ov)
    return reasons


def diff_census(prev, cur):
    """Ratchet diff of two link-census summaries (pure function, R15 单测点).

    判据（机制定性精确）：
      - **LNK2005 / LNK1169、以及任何非空 lib_overrides = 硬错误** ——
        导入库与本地定义冲突是 defect，不能用 /FORCE 掩盖，--rebaseline
        也不得绕过（hard_errors 对当前 census 直接拒绝）；
      - **LNK2005 重复定义（ODR）增长 = 硬回归** —— 永无正当增长理由；
      - **LNK2001/2019 未解析符号增长** 仅在 `units_linked` 未增长时算回归
        （S2 新增单元会合法地引入新引用 ⇒ 单元增长期 unresolved 增长是
        视野扩大而非退化，只进 advisory 报告）；
      - units_linked 缩水而 unresolved 增长 = 回归（比对面变小、问题反增）。

    返回 {'regressed': bool, 'reasons': [...], 'advisory': [...]}。
    """
    def _cnt(d, key):
        v = d.get(key) or {}
        return len(v) if isinstance(v, dict) else int(v or 0)

    p_dup, c_dup = _cnt(prev, 'duplicates'), _cnt(cur, 'duplicates')
    p_unr, c_unr = _cnt(prev, 'unresolved'), _cnt(cur, 'unresolved')
    p_u, c_u = int(prev.get('units_linked') or 0), int(cur.get('units_linked') or 0)
    reasons, advisory = [], []
    reasons.extend(hard_errors(cur))
    if c_dup > p_dup:
        reasons.append('duplicate definitions (LNK2005/LNK4006): %d -> %d' % (p_dup, c_dup))
    if c_unr > p_unr and c_u <= p_u:
        reasons.append('unresolved externs: %d -> %d (units_linked %d -> %d 未增)'
                       % (p_unr, c_unr, p_u, c_u))
    elif c_unr > p_unr:
        advisory.append('unresolved externs: %d -> %d（units_linked %d -> %d 增长期'
                        '视野扩大，advisory）' % (p_unr, c_unr, p_u, c_u))
    return {'regressed': bool(reasons), 'reasons': reasons, 'advisory': advisory}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--census', default=str(CENSUS))
    ap.add_argument('--limit', type=int, default=0,
                    help='only link the first N S2-passing units')
    ap.add_argument('--keep-objs', action='store_true',
                    help='keep the scratch .obj directory for inspection')
    ap.add_argument('--check', action='store_true',
                    help='ratchet gate: exit 1 on hard regression vs previous '
                         'link_census.json (LNK2005 增长 / 单元未增而 unresolved 增长)')
    ap.add_argument('--rebaseline', metavar='REASON',
                    help='force-refresh the census baseline (reason recorded)')
    args = ap.parse_args()

    census = json.loads(Path(args.census).read_text(encoding='utf-8'))
    passing = [r['unit'] for r in census['s2']['results'] if r['status'] == 'ok']
    if args.limit:
        passing = passing[:args.limit]
    print('S2-passing units to link: %d' % len(passing))
    if not passing:
        print('nothing to link')
        return 1

    obj_dir = os.path.join(pc.OBJ_DIR, 'link')
    os.makedirs(obj_dir, exist_ok=True)

    obj_paths, skipped = [], []
    for n, unit in enumerate(passing, 1):
        src = str(REPO / unit)
        obj = os.path.join(obj_dir, '%d.obj' % (abs(hash(unit)) % 10 ** 8))
        out, hard = pc.run_cl(
            ['/Fo' + pc.wpath(obj), pc.wpath(src)]
            + ['/I' + pc.wpath(d) for d in pc.INCLUDE_DIRS], timeout=180)
        if hard or not os.path.exists(obj):
            skipped.append((unit, hard or 'no obj'))
            continue
        obj_paths.append(obj)
    print('compiled %d/%d objs (%d skipped)' % (len(obj_paths), len(passing), len(skipped)))

    out_exe = os.path.join(obj_dir, 'pal3_link_probe.exe')
    print('linking %d objs ...' % len(obj_paths))
    try:
        text = run_link(obj_paths, out_exe)
    except Exception as e:
        print('[link] cannot prepare strict gbengine import library: %s' % e)
        return 1

    by_code, unresolved, duplicates, lib_overrides = parse_link_output(text)

    print('\n=== link census ===')
    print('linker errors by code:', dict(by_code.most_common()))
    print('unresolved external symbols: %d (referenced by %d sites)' % (
        len(unresolved), sum(len(v) for v in unresolved.values())))
    for sym, wheres in sorted(unresolved.items(), key=lambda kv: -len(kv[1]))[:15]:
        print('  %3dx  %s' % (len(wheres), sym[:70]))
    print('duplicate definitions: %d symbols' % len(duplicates))
    print('import-lib overrides (gbengine.dll, not ODR): %d symbols' % len(lib_overrides))
    for sym in list(lib_overrides)[:5]:
        print('  [lib] %s' % sym[:70])
    for sym, defs in sorted(duplicates.items(), key=lambda kv: -len(kv[1]))[:10]:
        print('  %s (%d defs)' % (sym[:60], len(defs) + 1))
        for _w in defs[:3]:
            print('      defined-at: %s' % _w[:120])

    if not args.keep_objs:
        import shutil
        shutil.rmtree(obj_dir, ignore_errors=True)

    summary = {
        'generated_at': datetime.now().isoformat(timespec='seconds'),
        'units_linked': len(obj_paths), 'units_skipped': len(skipped),
        'skipped': [{'unit': u, 'detail': d} for u, d in skipped],
        'errors_by_code': dict(by_code),
        'unresolved': {s: sorted(w) for s, w in
                       sorted(unresolved.items(), key=lambda kv: -len(kv[1]))},
        'duplicates': {s: sorted(set(d)) for s, d in
                       sorted(duplicates.items(), key=lambda kv: -len(kv[1]))},
        'lib_overrides': {s: sorted(set(d)) for s, d in
                          sorted(lib_overrides.items(), key=lambda kv: -len(kv[1]))},
    }
    if args.rebaseline:
        summary['rebaseline_reason'] = args.rebaseline

    # [link 门禁 2026-10-16] 棘轮语义：与旧 census 比对，硬回归时**不刷新**基线
    # （与 regression_detector 的 "NOT refreshing" 同构 ⇒ 退化持续可见）。
    # 退化修复后 --check 自动通过、刷新即恢复；确认可接受则 --rebaseline "<理由>" 显式前进。
    prev = None
    if OUT_JSON.exists():
        try:
            prev = json.loads(OUT_JSON.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            prev = None
    rc = 0
    hard = hard_errors(summary)
    if hard:
        print('[link-gate] ❌ 硬链接错误（--rebaseline 不可绕过）:')
        for r in hard:
            print('      - %s' % r)
        print('[link-gate] report NOT written: fix LNK2005/LNK1169 or the '
              'import-lib conflict instead of hiding it.')
        rc = 1
    else:
        if prev is not None:
            d = diff_census(prev, summary)
            for line in d['advisory']:
                print('[link-gate] ADVISORY: %s' % line)
            if d['regressed']:
                print('[link-gate] ❌ LINK 层回归（对照 %s）:' % prev.get('generated_at'))
                for r in d['reasons']:
                    print('      - %s' % r)
                if args.check:
                    print('[link-gate] NOT refreshing link_census.json（保持退化可见）。')
                    print('           确认后用 --rebaseline "<理由>" 显式重新对齐。')
                    rc = 1
            else:
                print('[link-gate] ✓ 无链接层回归（duplicates/unresolved 均未恶化）')

        if rc == 0 or args.rebaseline:
            OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
            OUT_JSON.write_text(json.dumps(summary, indent=1, ensure_ascii=False))
            print('report -> %s' % OUT_JSON)
        else:
            print('report NOT written (ratchet holds previous baseline)')
    return rc


if __name__ == '__main__':
    sys.exit(main())
