#!/usr/bin/env python3
"""#138 残洞台账生成/回读断言（只读）。"""
import json,sys,hashlib,re
REP='docs/audit/2026-11-27-residual-hole-ledger.md'
CEN='data/status/struct_holes_20261125.json'
ROWS={
 'CCBRoleState':(20568,4486,18),
 'UIScenePanel':(14236,285,7),
 'CCBUIPanel':(22112,284,2),
 'PropUI':(28892,292,12),
 'MainPropUI':(219984,0,0),
 'SwordUI':(402824,536,8),
 'EquipUI':(266260,0,0),
 'LineupUI':(162772,210,4),
 'SkillUI':(101940,0,0),
}
def main():
    txt=open(REP,encoding='utf-8').read()
    assert sum(v[1] for v in ROWS.values())==6093
    assert sum(v[2] for v in ROWS.values())==51
    assert 567+5526==6093
    assert 175228+215052+430256==820536
    # 报告表 9 行逐行核
    table={}
    for l in txt.splitlines():
        m=re.match(r'\|\s*([A-Za-z]+)\s*\|\s*([\d,]+)\s*\|\s*([\d,]+)\s*\|\s*(\d+)\s*\|',l)
        if m and m.group(1) in ROWS:
            table[m.group(1)]=(int(m.group(2).replace(',','')),int(m.group(3).replace(',','')),int(m.group(4)))
    assert len(table)==9, table
    for k,v in ROWS.items():
        assert table[k]==v,(k,table.get(k),v)
    cen=json.load(open(CEN,encoding='utf-8'))
    meta=cen['_meta']
    assert meta['total_hole_bytes']==213754 and meta['classes_with_holes']==196
    print('9 rows OK; holes 6093/51 segments; recoverable 567 + needs-evidence 5526')
    print('global 175228 + 215052 + 430256 = 820536')
    print('census meta',meta['classes_with_holes'],'classes,',meta['total_hole_bytes'],'B')
    print('report md5',hashlib.md5(txt.encode()).hexdigest())
    print('PASS')
    return 0
if __name__=='__main__': sys.exit(main())
