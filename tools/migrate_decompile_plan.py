"""一次性迁移：把「三份拷贝」收成三份真源（#208 一期）。

输入（只读）：
  data/annotations/skip_functions.json       1909 条 skip 登记（payload：name/reason/skip_reason/…）
  data/annotations/domain_exclude.json       117 classes + 4 types（类级域外排除）
  data/annotations/decompile_plan.json       2014 行 VA 决策（含 provenance 指回旧条目）

输出（写侧唯一源，入库后由 data.py 运行期查询）：
  data/annotations/decompile_plan/class_exclusions.json
  data/annotations/decompile_plan/external_exclusions.json
  data/annotations/decompile_plan/entity_decisions.json

口径（lead #208 seq6 裁定）：
  external = plan 里 reason ∈ {CRT_RUNTIME, IMPORTED_SYMBOL}（963 条，间接判据：
             imported_dll.json 为空，只能靠 reason；将来补表可升级为 module!symbol）
  entity   = 其余 VA（1051 条）：NEEDS_PROBE 690 / thunk / 产物对 / 只有签名 / 空体
  class    = domain_exclude 的 117 classes + 4 types（不是 177；177 是 codegen 侧
             should_skip_class 的命中数，含非 domain 来源，两者不等）

每行必带 reason / provenance / evidence_level：
  A = 行内容逐字段来自旧文件条目（可逐字节追）
  B = 间接判据（如 external 靠 reason 反推，不是模块/导入表直接判）

本脚本**只跑一次**；不入 cli.py / codegen all。`--verify` 只比对 pal3/src 树 sha，不写盘。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANN = os.path.join(ROOT, 'data', 'annotations')
OUT = os.path.join(ANN, 'decompile_plan')
EXTERNAL_REASONS = {'CRT_RUNTIME', 'IMPORTED_SYMBOL'}
PAYLOAD_KEYS = ('name', 'reason', 'skip_reason', 'type', 'source', 'declaration_only',
                'target_addr', 'target_name', 'object_addr', 'source_owner', 'regen_path')


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def tree_sha():
    """pal3/src 内容 sha（排除每次生成都变的 _manifest.json 时间戳）。"""
    files = []
    for dirpath, _dirs, names in os.walk(os.path.join(ROOT, 'pal3', 'src')):
        for n in names:
            if n == '_manifest.json':
                continue
            p = os.path.join(dirpath, n)
            files.append(p)
    files.sort()
    h = hashlib.sha256()
    for p in files:
        rel = os.path.relpath(p, ROOT)
        h.update(rel.encode('utf-8') + b'\0')
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
    return h.hexdigest()


def build():
    dom = load(os.path.join(ANN, 'domain_exclude.json'))
    rows = load(os.path.join(ANN, 'decompile_plan.json')).get('decisions') or []
    skip = load(os.path.join(ANN, 'skip_functions.json')) if os.path.exists(
        os.path.join(ANN, 'skip_functions.json')) else {}

    classes = {}
    for name in sorted((dom.get('classes') or {})):
        classes[name] = {
            'name': name, 'kind': 'class', 'decision': 'exclude',
            'reason': 'NON_GAME_DOMAIN', 'provenance': 'domain_exclude.json#classes.%s' % name,
            'evidence_level': 'A',
        }
    for name in sorted((dom.get('types') or {})):
        classes[name] = {
            'name': name, 'kind': 'type', 'decision': 'exclude',
            'reason': 'NON_GAME_DOMAIN', 'provenance': 'domain_exclude.json#types.%s' % name,
            'evidence_level': 'A',
        }

    external = []
    entity = []
    for r in rows:
        va = str(r['va']).lower()
        base = {'va': va, 'decision': 'exclude', 'reason': r.get('reason'),
                'provenance': r.get('provenance') or 'decompile_plan.json#%s' % va,
                'rule_fired': r.get('rule_fired') or []}
        payload = skip.get(va)
        if r.get('reason') in EXTERNAL_REASONS:
            base['evidence_level'] = 'B'   # 间接判据：imported_dll.json 为空
            base['basis'] = 'reason:%s（间接判据，imported_dll.json 为空）' % r.get('reason')
            # external 行也要保留 skip 的 name payload：emit 的地址闸按
            # [合成物名] 过滤，0x005090a0 这类 CRT init 只靠 name 才能命中。
            if isinstance(payload, dict) and payload.get('name'):
                base['name'] = payload['name']
            external.append(base)
            continue
        if isinstance(payload, dict):
            for k in PAYLOAD_KEYS:
                if k in payload:
                    base[k] = payload[k]
            base['evidence_level'] = 'A'
            base['basis'] = 'skip_functions.json#%s' % va
        else:
            base['evidence_level'] = 'A'
            base['basis'] = 'decompile_plan.json#%s（provenance 指回旧条目）' % va
        entity.append(base)

    external.sort(key=lambda x: int(x['va'], 16))
    entity.sort(key=lambda x: int(x['va'], 16))
    return classes, external, entity


def write(path, obj):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(obj, indent=1, ensure_ascii=False) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description='一次性迁移 skip/plan → 三份真源')
    ap.add_argument('--verify', action='store_true', help='只比对 pal3/src 树 sha，不写盘')
    ap.add_argument('--check', action='store_true', help='校验已落盘三文件的计数/覆盖，不写盘')
    args = ap.parse_args(argv)

    classes, external, entity = build()
    va_total = len(external) + len(entity)
    if va_total != 2014:
        raise SystemExit('[FAIL] VA 覆盖 %d != 2014' % va_total)
    if len(external) != 963 or len(entity) != 1051:
        raise SystemExit('[FAIL] external/entity = %d/%d，期望 963/1051'
                         % (len(external), len(entity)))
    if len(classes) != 121:
        raise SystemExit('[FAIL] class_exclusions = %d，期望 117+4=121' % len(classes))
    empty_prov = [x for x in external + entity if not x.get('provenance')]
    if empty_prov:
        raise SystemExit('[FAIL] %d 行缺 provenance' % len(empty_prov))

    if args.check:
        for name, expect in (('class_exclusions.json', 121), ('external_exclusions.json', 963),
                             ('entity_decisions.json', 1051)):
            data = load(os.path.join(OUT, name))
            n = len(data)
            print('[check] %-26s %d（期望 %d）%s' % (name, n, expect, 'OK' if n == expect else 'FAIL'))
            if n != expect:
                return 1
        return 0

    if args.verify:
        print('[verify] pal3/src tree_sha=%s' % tree_sha())
        return 0

    os.makedirs(OUT, exist_ok=True)
    write(os.path.join(OUT, 'class_exclusions.json'), classes)
    write(os.path.join(OUT, 'external_exclusions.json'), external)
    write(os.path.join(OUT, 'entity_decisions.json'), entity)
    print('[write] class=%d external=%d entity=%d sum=%d'
          % (len(classes), len(external), len(entity), len(external) + len(entity)))
    print('[verify] pal3/src tree_sha=%s' % tree_sha())
    return 0


if __name__ == '__main__':
    sys.exit(main())
