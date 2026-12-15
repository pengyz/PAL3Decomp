"""apply 阶段「已知阻塞 struct」账本（2026-12-15，Phase A / A1）。

## 为什么存在

apply 对 4 个 UDT（`CEffCamera` / `CEffTemplate` / `CEffTime` / `GameObject`）
每轮都报 `INCOMPLETE` 导入失败并 `idc.qexit(4)`，使 `apply && export && codegen`
永远停在第一步 —— `pipeline/cli.py loop` 全链因此无法跑完。

`docs/audit/2026-12-14-ceff-gameobject-size.md`（#761）已用只读取证判定这 4 类
**当前无二进制证据**（无 ctor、无 `operator new` 调用点、IDB 无条目），
不能靠「认证 binary_size」消除；而按项目纪律，无证据不得猜测性改 annotation。

## 解法：严格匹配的已知阻塞账本（fail-closed）

把这 4 类登记成**已知阻塞**：

- 只有「本轮失败集合 == 账本期望集合」才放行（`exit 0`）；
- **任何新增失败、或同一 struct 换了失败原因**，都判 unexpected ⇒ `exit 4`；
- 缺账本文件 = 无任何已知阻塞 = 任何失败都 unexpected（不存在「缺文件就放行」）；
- 账本条目只是把「已知且已裁定暂不可修」的噪声从门禁里摘出去，**不是把失败洗白**。

## 账本格式

```json
{
  "schema": 1,
  "generated_at": "2026-12-15T12:30:00",
  "entries": [
    {"struct": "CEffCamera", "reason": "incomplete_udt",
     "first_seen": "2026-12-15", "last_seen": "2026-12-15",
     "note": "#761 C 级：无二进制证据，暂不可修"}
  ],
  "last_run": {"matched": [...], "unexpected": [...]}
}
```

匹配键是 `(struct, reason)` 二元组；`last_run` 是观测记录，**不参与匹配**，
且 `unexpected` 永不写进 `entries`（否则下一轮就被静默放行）。
"""
import json
import os
import time

LEDGER_REL = os.path.join('data', 'status', 'apply_blocked_structs.json')
SCHEMA = 1

# 可放行的失败原因类；其余一律 'other' → unexpected。
REASON_KINDS = ('incomplete_udt', 'binary_mismatch')


def reason_class(err):
    """把自由文本错误映射成有限原因类（匹配键的一部分）。"""
    s = str(err or '').lower()
    if 'incomplete' in s:
        return 'incomplete_udt'
    if 'binary' in s or 'out of bounds' in s:
        return 'binary_mismatch'
    return 'other'


def load_ledger(path):
    """读账本；缺失/损坏返回 None（= 无已知阻塞）。"""
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def expected_keys(ledger):
    """账本期望集合 {(struct, reason)}。"""
    out = set()
    if not isinstance(ledger, dict):
        return out
    for e in ledger.get('entries') or []:
        if not isinstance(e, dict):
            continue
        s, r = e.get('struct'), e.get('reason')
        if s and r:
            out.add((s, r))
    return out


def classify(s_fail, ledger):
    """把本轮失败分成 matched（已知阻塞）与 unexpected（必须拦截）。

    `s_fail` 形如 `[('CEffCamera', 'INCOMPLETE UDT ...'), ...]`。
    纯函数，便于单测。
    """
    exp = expected_keys(ledger)
    matched, unexpected = [], []
    for item in (s_fail or []):
        if not isinstance(item, (tuple, list)) or len(item) < 2:
            unexpected.append({'struct': repr(item), 'reason': 'malformed',
                               'error': ''})
            continue
        sname, err = item[0], item[1]
        rc = reason_class(err)
        rec = {'struct': sname, 'reason': rc, 'error': str(err)[:200]}
        if (sname, rc) in exp and rc in REASON_KINDS:
            matched.append(rec)
        else:
            unexpected.append(rec)
    return {'matched': matched, 'unexpected': unexpected}


def record_run(ledger, result, now=None):
    """更新账本的 `last_seen` 与 `last_run`（不新增 entries）。返回新 dict。"""
    now = now or time.strftime('%Y-%m-%d')
    d = dict(ledger) if isinstance(ledger, dict) else {'schema': SCHEMA, 'entries': []}
    entries = []
    matched_keys = {(m.get('struct'), m.get('reason')) for m in result.get('matched') or []}
    for e in d.get('entries') or []:
        if not isinstance(e, dict):
            continue
        e2 = dict(e)
        if (e2.get('struct'), e2.get('reason')) in matched_keys:
            e2['last_seen'] = now
        entries.append(e2)
    d['entries'] = entries
    d['schema'] = d.get('schema') or SCHEMA
    d['generated_at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    d['last_run'] = {
        'matched': result.get('matched') or [],
        'unexpected': result.get('unexpected') or [],
    }
    return d


def write_ledger(path, ledger):
    """原子写账本（tmp + replace），失败抛 OSError。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(ledger, f, ensure_ascii=False, indent=1)
        f.write('\n')
    os.replace(tmp, path)


def make_seed(reason='incomplete_udt', note=''):
    """生成初始账本条目（供一次性播种脚本使用）。"""
    return {'schema': SCHEMA,
            'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'entries': [], 'last_run': {'matched': [], 'unexpected': []},
            '_seed_reason': reason, '_seed_note': note}
