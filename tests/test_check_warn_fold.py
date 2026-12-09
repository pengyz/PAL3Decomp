import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline'))
import check_annotations as ca

def test_fold_groups_and_keeps_counts():
    ws = ['OVERLAP-VIEW: a', 'OVERLAP-VIEW: b', 'N32 合计 3', 'N27 x', 'REF: stale']
    out = ca.fold_advisory_warnings(ws)
    assert any('2 条' in x and '重叠视图' in x for x in out)
    assert any('1 条' in x and '虚声明' in x for x in out)
    assert any('REF' in x or '生成树' in x for x in out)

def test_fold_empty_and_unknown():
    assert ca.fold_advisory_warnings([]) == []
    out = ca.fold_advisory_warnings(['SOMETHING-ELSE'])
    assert len(out) == 1 and '其它' in out[0]
