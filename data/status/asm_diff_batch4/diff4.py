#!/usr/bin/env python3
"""#558 四单元 truth vs 当前 COD 四数/逐函数 diff 计数（只读）。"""
import json
import os
import sys

REPO = '/home/peng/workspace/PAL3Decomp'
sys.path.insert(0, REPO + '/tools')
from asm_diff import compare, parse_cod, parse_truth  # noqa: E402

UNITS = ['CCBSkillWindow', 'CCBStageEffect', 'CEffCylinder', 'CEffShock']


def main():
    out = {}
    for u in UNITS:
        truth, _ = parse_truth(f'{REPO}/data/status/asm_diff_batch4/{u}.json')
        cod = parse_cod(f'/tmp/asm558/{u}.cod')
        res = compare(truth, cod)
        rows = [r for r in res['rows'] if r.get('status') == 'DIFF']
        out[u] = {'four': res['stats'],
                  'diff_functions': [r['function'] for r in rows]}
        print(u, res['stats'], 'DIFF_FUNCS=', len(rows))
        for r in rows:
            print('  ', r['function'])
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
