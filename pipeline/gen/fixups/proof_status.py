"""fixup proof_status 事实标准（#650）。

字段语义（Human 定的事实标准：**demo 决定处置**）：

- ``idb_gap_demo``     已用 demo 证明「补 IDB 类型即可，规则可删」
- ``annotation_demo``  已用 demo 证明「补注解即可，规则可删」
- ``keep_unproven``    demo 证明补数据/注解都解决不了，保留；必须带
                       ``unproven_reason``（一句具体原因）+ ``demo_ref``（指向 doc 章节/记录 key）
- ``unknown``          尚未做 demo

本模块是清单的唯一读点：输入 = ``data/status/fixup_full_audit.json`` + #647 判据
（``idb_type_gap``）+ #644 不可表达保留（``papering_over`` 且 ``annotation_expressible`` 为假），
输出 = ``data/status/fixup_proof_status.json``；``check_annotations.py`` 的
``[FixupProof]`` advisory 段直接消费本模块，不另建第二份计数。
"""
from __future__ import annotations

import json
import os
import time

STATUS_VALUES = ('idb_gap_demo', 'annotation_demo', 'keep_unproven', 'unknown')

_HERE = os.path.dirname(os.path.abspath(__file__))
_PIPELINE_GEN = os.path.dirname(_HERE)
REPO_ROOT = os.path.dirname(os.path.dirname(_PIPELINE_GEN))

AUDIT_PATH = os.path.join(REPO_ROOT, 'data', 'status', 'fixup_full_audit.json')
STATUS_PATH = os.path.join(REPO_ROOT, 'data', 'status', 'fixup_proof_status.json')
_ZH_STATUS = {
    'idb_gap_demo': '补 IDB 类型可删',
    'annotation_demo': '补注解可删',
    'keep_unproven': '保留待证',
    'unknown': '未做 demo',
}

# 已判定的少数条目（其余由 audit 的 root_cause 派生）。demo_ref 指向 #648 文档。
_KEEP_UNPROVEN = {
    '_fix_618_free_artifacts': {
        'unproven_reason': 'VA 编码伪名/伪 hook 形参，注解层无对应载体；hexrays_inherent 的 IDA SDK 行号待补',
        'demo_ref': 'docs/audit/2026-12-10-fixup-necessity.md §1 行4',
    },
    '_fix_641_cleanup': {
        'unproven_reason': '逐行位面/间接调用文本修，只消 C 错，注解无法表达这些生成契约',
        'demo_ref': 'docs/audit/2026-12-10-fixup-necessity.md §1 行3',
    },
}


class ProofStatusError(ValueError):
    """proof_status 字段非法（值不在四值 / keep_unproven 缺原因或指针）。"""


def validate_entry(name, entry):
    """校验单条记录；返回规范化后的 proof_status。"""
    status = entry.get('proof_status')
    if status not in STATUS_VALUES:
        raise ProofStatusError('fixup %s: proof_status=%r 不在四值 %s' % (name, status, STATUS_VALUES))
    if status == 'keep_unproven':
        for k in ('unproven_reason', 'demo_ref'):
            v = (entry.get(k) or '').strip()
            if not v:
                raise ProofStatusError('fixup %s: keep_unproven 缺 %s' % (name, k))
    return status


def _audit_rows(path=AUDIT_PATH):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    return d.get('rows') or []


def build_rows(audit_path=AUDIT_PATH):
    """从 #644 审计 + #647 判据派生一份 proof_status 清单（115 条）。"""
    rows = []
    for r in _audit_rows(audit_path):
        name = r.get('name')
        if not name:
            continue
        rec = {'name': name, 'file': r.get('file'), 'line': r.get('line')}
        if name in _KEEP_UNPROVEN:
            rec.update(_KEEP_UNPROVEN[name])
            rec['proof_status'] = 'keep_unproven'
        elif r.get('root_cause') == 'idb_type_gap':
            rec['proof_status'] = 'idb_gap_demo'
            rec['demo_ref'] = 'docs/audit/2026-12-10-fixup-admissibility.md §3 / fixup_full_audit.json %s' % name
        else:
            rec['proof_status'] = 'unknown'
        validate_entry(name, rec)
        rows.append(rec)
    return rows


def summary(rows):
    counts = {s: 0 for s in STATUS_VALUES}
    for r in rows:
        counts[validate_entry(r['name'], r)] += 1
    unknown = sorted(r['name'] for r in rows if r['proof_status'] == 'unknown')
    return {
        'total': len(rows),
        'unknown': counts['unknown'],
        'keep_unproven': counts['keep_unproven'],
        'demo_done': counts['idb_gap_demo'] + counts['annotation_demo'],
        'counts': counts,
        'unknown_names': unknown,
    }


def format_advisory(rows, limit=20):
    s = summary(rows)
    lines = ['[FixupProof] unknown=%d / keep_unproven=%d / demo_done=%d（总 %d 条）'
             % (s['unknown'], s['keep_unproven'], s['demo_done'], s['total'])]
    names = s['unknown_names']
    if names:
        shown = names[:limit]
        for n in shown:
            line = [r for r in rows if r['name'] == n][0]
            lines.append('  unknown: %s (%s:%s)' % (n, line.get('file'), line.get('line')))
        if len(names) > limit:
            lines.append('  …余 %d 条 unknown（PAL3_FIXUP_PROOF_FULL=1 看全量）' % (len(names) - limit))
    return '\n'.join(lines)


def write_inventory(rows, path=STATUS_PATH):
    s = summary(rows)
    payload = {
        'meta': {
            'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'source': 'data/status/fixup_full_audit.json + docs/audit/2026-12-10-fixup-admissibility.md',
            'status_values': list(STATUS_VALUES),
            'counts': s['counts'],
            'total': s['total'],
            'note': 'unknown 不阻断门禁；keep_unproven 必须带 unproven_reason+demo_ref',
        },
        'rows': rows,
    }
    tmp = path + '.tmp'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return payload


def main():
    rows = build_rows()
    payload = write_inventory(rows)
    print('wrote %s: %d rows' % (STATUS_PATH, len(rows)))
    print(format_advisory(rows, limit=200 if os.environ.get('PAL3_FIXUP_PROOF_FULL') == '1' else 20))


if __name__ == '__main__':
    main()
