#!/usr/bin/env python3
"""C11c 复核报告数字校验（#168）。

只读：不写 #165 原报告、不写 annotation、不跑管线。
输出确定性：同一时点连跑两遍 md5 相同。

用法：python3 docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review-check.py
退出码：0=全部断言 PASS；1=有 FAIL。
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path('/home/peng/workspace/PAL3Decomp')
PACK = ROOT / 'docs/ui-inventory/2026-11-28-r8-c11c-rename-pack.md'
SNAP = ROOT / 'docs/audit/2026-11-29-r8-c11c-rename-pack-snapshot.md'
GEN = ROOT / 'docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-gen.py'
REVIEW = ROOT / 'docs/ui-inventory/2026-11-28-r8-c11c-rename-pack-review.md'
SWORD = ROOT / 'data/annotations/structs/SwordUI.json'
CENSUS = ROOT / 'data/status/struct_holes_20261125.json'

ITEMS = [
    ('0x204', 8, 'm_unk_0x204'),
    ('0x5548', 8, 'm_unk_0x5548'),
    ('0x5551', 3, 'm_unk_0x5551'),
    ('0x61AA8', 40, 'm_unk_0x61AA8'),
    ('0x62585', 3, 'm_unk_0x62585'),
]
GAP = ('0x5554', '0x5559', 5)
fail = []


def check(cond, msg):
    print(('PASS  ' if cond else 'FAIL  ') + msg)
    if not cond:
        fail.append(msg)


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def main():
    # 1. 复用判定：磁盘报告 138 行 / md5 bcde28fd
    lines = PACK.read_text().splitlines()
    check(len(lines) == 144, f'pack lines == 144 (got {len(lines)})')
    check(md5(PACK) == 'e9ab44b1a98235c45571e5675464f03c',
          f'pack md5 == e9ab44b1... (got {md5(PACK)})')
    check(SNAP.exists() and md5(SNAP) == 'e9ab44b1a98235c45571e5675464f03c',
          'snapshot exists with pack md5')

    # 2. 生成器重跑到 /tmp，断言 lines/rows/as 与退出码
    tmp = Path('/tmp/c11c-review-check-rerun.md')
    dst = Path('/tmp/c11c-review-check-gen.py')
    src = GEN.read_text()
    import re
    src = re.sub(r"^ROOT = .*$", f"ROOT = {str(ROOT)!r}", src, count=1, flags=re.M)
    src = re.sub(r"^OUT = .*$", f"OUT = {str(tmp)!r}", src, count=1, flags=re.M)
    dst.write_text(src)
    r = subprocess.run([sys.executable, str(dst)], capture_output=True, text=True)
    out = r.stdout.strip()
    print('gen:', out)
    check(r.returncode == 0, f'generator exit 0 (got {r.returncode})')
    check('lines=144' in out and 'rows=5' in out and 'as=17' in out,
          'generator reports lines=144 rows=5 as=17')

    # 3. 条目边界：offset+len==止点，止点<=下一员，gap 只在 0x5551 后且为 5B
    d = json.loads(SWORD.read_text())
    members = {k.lower(): v for k, v in d['known_members'].items()}
    offs = sorted(int(k, 16) for k in members)
    for off_s, ln, name in ITEMS:
        off = int(off_s, 16)
        ent = members.get(off_s.lower())
        check(ent is not None and ent.get('name') == name and
              ent.get('type') in (f'int[{ln}]', f'int[{ln//4}]', f'unsigned char[{ln}]'),
              f'{off_s} name/type == {name} / len {ln}')
        end = off + ln
        nxt = next((o for o in offs if o > off), d['binary_size'])
        check(end <= nxt, f'{off_s}+{ln}=={hex(end)} <= next {hex(nxt)}')
        gap = nxt - end
        if off_s == '0x5551':
            check(gap == 5, f'0x5551 gap == 5 (got {gap})')
            check((hex(end), hex(nxt), gap) == GAP, '0x5551 gap == 0x5554..0x5559/5B')
        else:
            check(gap == 0, f'{off_s} gap == 0 (got {gap})')

    # 4. census 洞：SwordUI 有 0x5554..0x5559/5B
    c = json.loads(CENSUS.read_text())
    sword = next(x for x in c['classes'] if x.get('cls') == 'SwordUI')
    check([int(h[0], 16) for h in sword['holes']] ==
          sorted(int(h[0], 16) for h in sword['holes']), 'census holes sorted')
    check(['0x5554', '0x5559', 5] in sword['holes'],
          'census contains 0x5554..0x5559/5B')
    check(sword['size'] == 402824 and sword['members'] == 106 and
          sword['hole_bytes'] == 536 and sword['total_holes'] == 8,
          'census SwordUI size/members/hole_bytes/total_holes')

    # 5. 影响面逐条计数（与复核 §2c 同口径）
    for _, _, name in ITEMS:
        docs = subprocess.run(['grep', '-rlF', name, 'docs', '--include=*.md'],
                              cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        structs = subprocess.run(['grep', '-rlF', name, 'data/annotations/structs',
                                  '--include=*.json'], cwd=ROOT,
                                 capture_output=True, text=True).stdout.splitlines()
        funcs = subprocess.run(['grep', '-roF', name, 'data/annotations/functions'],
                               cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        globs = subprocess.run(['grep', '-oF', name, 'data/annotations/globals.json'],
                               cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        heads = subprocess.run(['grep', '-rlF', name, 'pal3/src', '--include=*.h'],
                               cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
        print(f'COUNTS {name} docs={len(docs)} structs={len(structs)} '
              f'functions={len(funcs)} globals={len(globs)} headers={len(heads)}')
        want_docs = 8 if name in ('m_unk_0x204', 'm_unk_0x5548') else 9
        check(len(docs) == want_docs, f'{name} docs=={want_docs} (got {len(docs)})')
        check(len(structs) == 1 and len(funcs) == 0 and len(globs) == 0 and len(heads) == 1,
              f'{name} structs=1 functions=0 globals=0 headers=1')

    # 6. 复核报告自身指纹 + 关键数字行存在
    txt = REVIEW.read_text()
    check('e9ab44b1a98235c45571e5675464f03c' in txt, 'review cites pack md5 rev6')
    check('8 写 6 读' in txt, 'review cites 0x5551 8写6读')
    check('0x5554' in txt and '0x5559' in txt, 'review cites 0x5554/0x5559 gap')
    print(f'PACK   md5={md5(PACK)} lines={len(lines)}')

    if fail:
        print(f'FAILED {len(fail)}')
        return 1
    print('OK all checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
