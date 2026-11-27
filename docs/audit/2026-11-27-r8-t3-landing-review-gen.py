#!/usr/bin/env python3
"""CCBUIPanel 落位第三方核对生成器/回读（#136）。只读。"""
import json, sys, hashlib, re
ANN='data/annotations/structs/CCBUIPanel.json'
DIFF='data/status/archive/r8_t3_census_diff_20261127.json'
REP='docs/audit/2026-11-27-r8-t3-landing-review.md'
def main():
    j=json.load(open(ANN)); d=json.load(open(DIFF))
    assert j['binary_size']==22112
    assert [b['name'] for b in j['bases']]==['UIListBox'] and j['base_size']==72
    assert len(j['known_members'])==11
    seg=[72,16,272,152,18088,16,224,1368,1368,524,12]
    assert sum(seg)==22112, sum(seg)
    b=d['before']; a=d['after']
    assert b['hole_bytes']==6288 and len(b['holes'])==18
    assert a['hole_bytes']==284 and len(a['holes'])==2
    assert sum(h[2] for h in b['holes'])==6288
    assert sum(h[2] for h in a['holes'])==284
    txt=open(REP,encoding='utf-8').read()
    # 尾部活字段证据必须出现
    for s in ['sub_44A2E0','[esi+5654h]','[esi+5658h]','[esi+565Ch]','L115308']:
        assert s in txt, s
    rows=[l for l in txt.splitlines() if l.startswith('| `0x') and l.count('|')>=5]
    print('member table rows',len(rows))
    assert len(rows)>=11
    print('ann md5',hashlib.md5(open(ANN,'rb').read()).hexdigest())
    print('report md5',hashlib.md5(txt.encode()).hexdigest())
    print('PASS size22112/11members/18->2 holes/6288->284/tail-live')
    return 0
if __name__=='__main__': sys.exit(main())
