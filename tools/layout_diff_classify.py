#!/usr/bin/env python3
"""布局差异分类器（#747）。

纯离线：输入只有 `data/status/s4_diff_detail.json` 的 partial 条目
（`orig_hex/comp_hex/diffs/size/compiled_len`），不读 IDB、不反汇编。

五类判据（见 docs/audit/2026-12-14-layout-diff-tool.md）：
- layout_shift：编译体是原体的整体字节平移（k 字节错位后高比例重合）
- array_stride：差异按固定周期（4/8/12/16/20/24/28/32）成组出现
- stack_frame：差异集中在函数首尾（prologue/epilogue 窗口）
- const_pool：差异落在 4 字节常量操作数上（值为 literal_pool/.rdata 地址）
- non_layout：以上都不命中（含分支极性等纯语义差异）

`--stats` 打印 `[LayoutDiff] ...` 行；`--json` 输出逐条分类。
"""
from __future__ import annotations

import argparse
import json
import os
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DETAIL = ROOT / 'data/status/s4_diff_detail.json'
POOL = ROOT / 'data/annotations/literal_pool.json'
IDA = ROOT / 'asm/pal3/ida_structs.json'
OUT = ROOT / 'data/status/layout_diff_classification.json'

PERIODS = (8, 12, 16, 20, 24, 28, 32, 40, 48, 64)
CLASSES = ('layout_shift', 'array_stride', 'stack_frame', 'const_pool', 'non_layout')


def _pool_vas():
    """已知全局地址集合（离线文件）：

    - `data/annotations/literal_pool.json` 的 entries 键（池内字符串/表地址）
    - `asm/pal3/ida_structs.json` 的 `_globals` 键（导出层全局）

    只收这两份已知地址，不比「.rdata 区间」猜——区间会把普通立即数全吞进来。
    """
    out = set()
    try:
        d = json.loads(POOL.read_text(encoding='utf-8'))
        entries = d.get('entries') if isinstance(d, dict) else None
        if isinstance(entries, dict):
            out.update(int(k, 16) for k in entries)
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    try:
        d = json.loads(IDA.read_text(encoding='utf-8'))
        for k in (d.get('_globals') or {}):
            try:
                out.add(int(k, 16))
            except (TypeError, ValueError):
                pass
    except (OSError, json.JSONDecodeError):
        pass
    return out


def _hex_bytes(item):
    try:
        return bytes.fromhex(item.get('orig_hex') or ''), bytes.fromhex(item.get('comp_hex') or '')
    except ValueError:
        return b'', b''


def _shift_match(orig: bytes, comp: bytes, k: int) -> float:
    if k == 0:
        n = min(len(orig), len(comp))
        eq = sum(1 for i in range(n) if orig[i] == comp[i])
        return eq / n if n else 0.0
    a = orig[k:]
    b = comp[:len(comp) - k]
    n = min(len(a), len(b))
    if n <= 0:
        return 0.0
    eq = sum(1 for i in range(n) if a[i] == b[i])
    return eq / n


def classify_item(item, pool_vas=None):
    """返回 ({class, evidence, properties}).

    判据只用条目自带字段；`evidence` 写明规则名与关键数字，可人工复核。
    """
    diffs = [int(x) for x in (item.get('diffs') or [])]
    size = int(item.get('size') or 0)
    clen = int(item.get('compiled_len') or 0)
    orig, comp = _hex_bytes(item)
    props = {'n_diff': len(diffs), 'size': size, 'compiled_len': clen}
    hits = []

    # 1) stack_frame：所有差异落在首 12 字节或末 12 字节（含首尾各一段）
    head = [d for d in diffs if d < 12]
    tail = [d for d in diffs if size and d >= size - 12]
    if len(diffs) >= 3 and size >= 16 and len(head) + len(tail) >= len(diffs) * 0.8:
        hits.append(('stack_frame', 'prologue_epilogue head=%d tail=%d n=%d' % (len(head), len(tail), len(diffs))))

    # 2) layout_shift：整体平移。
    #    判据收紧：只看「差异位置」在错位后是否与原字节相等——
    #    否则「大部分字节相同、少数位置任意差」的函数会被误判成平移。
    best_k, best_frac = 0, 0.0
    if orig and comp and len(diffs) >= 3:
        for k in range(2, 9):
            ok = 0
            for d in diffs:
                if d - k >= 0 and d < len(comp) and d - k < len(orig) and comp[d] == orig[d - k]:
                    ok += 1
                elif d + k < len(orig) and d < len(comp) and comp[d] == orig[d + k]:
                    ok += 1
            frac = ok / len(diffs)
            if frac > best_frac:
                best_k, best_frac = k, frac
    if best_k and best_frac >= 0.8:
        hits.append(('layout_shift', 'byte_shift k=%d diffpos_match=%.0f%%' % (best_k, best_frac * 100)))

    # 3) array_stride：差异按元素步长成组，且相邻组代码字节相似（排除普通 4B 对齐散点）
    for p in PERIODS:
        groups = sorted({(d // p) * p for d in diffs})
        if len(groups) < 4:
            continue
        gaps = [groups[i + 1] - groups[i] for i in range(len(groups) - 1)]
        if not (gaps and all(g == p for g in gaps)):
            continue
        # 组间代码相似度：orig[g:g+p) 与 orig[g+p:g+2p) 的重合率
        sims = []
        for g in groups[:-1]:
            a = orig[g:g + p]
            b = orig[g + p:g + 2 * p]
            n = min(len(a), len(b))
            if n < 4:
                continue
            sims.append(sum(1 for i in range(n) if a[i] == b[i]) / n)
        if sims and sum(sims) / len(sims) >= 0.6:
            hits.append(('array_stride', 'periodic diffs period=%d groups=%d group_sim=%.0f%%'
                         % (p, len(groups), 100 * sum(sims) / len(sims))))
            break

    # 4) const_pool：差异落在 4 字节常量操作数上，且该常量是池/.rdata 地址
    pool = pool_vas if pool_vas is not None else _pool_vas()
    const_hit = None
    if orig and comp:
        for d in diffs:
            for start in range(max(0, d - 3), d + 1):
                for buf, tag in ((orig, 'orig'), (comp, 'comp')):
                    if start + 4 > len(buf):
                        continue
                    v = struct.unpack('<I', buf[start:start + 4])[0]
                    if v in pool:
                        const_hit = 'const_operand %s @%d = 0x%08X' % (tag, start, v)
                        break
                if const_hit:
                    break
            if const_hit:
                break
    if const_hit:
        hits.append(('const_pool', const_hit))

    if hits:
        priority = {'layout_shift': 4, 'array_stride': 3, 'stack_frame': 2, 'const_pool': 1}
        hits.sort(key=lambda h: priority.get(h[0], 0), reverse=True)
        klass, why = hits[0]
        ev = why + ('; secondary=' + ','.join(h[0] for h in hits[1:]) if len(hits) > 1 else '')
    else:
        klass, ev = 'non_layout', 'no layout rule hit (semantic/register/branch)'
    props['hits'] = [h[0] for h in hits]
    return {'class': klass, 'evidence': ev, 'properties': props}


def classify_units(units, pool_vas=None):
    pool = pool_vas if pool_vas is not None else _pool_vas()
    out = {'units': {}, 'stats': {c: 0 for c in CLASSES}, 'items': 0}
    for unit, items in (units or {}).items():
        rows = []
        for it in items or []:
            res = classify_item(it, pool)
            res.update({'unit': unit, 'symbol': it.get('symbol'), 'name': it.get('name'), 'va': it.get('va')})
            rows.append(res)
            out['stats'][res['class']] += 1
            out['items'] += 1
        out['units'][unit] = rows
    out['generated_from'] = 'data/status/s4_diff_detail.json'
    return out


def fmt_stats(stats, items):
    return ('[LayoutDiff] layout=%d array=%d stack=%d const=%d non_layout=%d (items=%d)'
            % (stats['layout_shift'], stats['array_stride'], stats['stack_frame'],
               stats['const_pool'], stats['non_layout'], items))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--detail', default=str(DETAIL))
    ap.add_argument('--json', default=str(OUT))
    ap.add_argument('--stats', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    d = json.loads(Path(args.detail).read_text(encoding='utf-8'))
    units = d.get('units') if isinstance(d, dict) else None
    if args.limit and isinstance(units, dict):
        units = dict(list(units.items())[:args.limit])
    res = classify_units(units)
    Path(args.json).write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(fmt_stats(res['stats'], res['items']))
    print('-> %s' % args.json)


if __name__ == '__main__':
    main()
