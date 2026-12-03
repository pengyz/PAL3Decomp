"""#366：_ns_udts.h 内联 union 的按值引用必须让「被引用类型先可见」。

文本级 fixture：不跑 codegen，只验证 emit_headers 的排序判据——
1) 数组形态 `Type name[2];` 也属于按值引用（旧正则漏掉 → 块被误判自含 → C2079）；
2) 引用别处生成类型的块必须进 dep 组（排在 byval include 之后）。
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

from pipeline.gen.stages.emit_headers import (  # noqa: E402
    _byval_decl_types, _block_depends_byval,
)

PRIM = {'int', 'char', 'unsigned', 'void', 'float'}


def test_array_decl_counts_as_byval():
    lines = [
        'union {',
        '    tagTeamSlotsBOverlay combat;',
        '    tagOther arr[2];',
        '    int n;',
        '};',
    ]
    assert _byval_decl_types(lines, PRIM) == {'tagTeamSlotsBOverlay', 'tagOther'}


def test_pointer_decl_is_not_byval():
    lines = ['tagOther *p;', 'int n;']
    assert _byval_decl_types(lines, PRIM) == set()


def test_block_with_array_member_depends():
    blk = ['union {', '    tagOther arr[2];', '};']
    assert _block_depends_byval(blk, {'tagOther'}) is True


def test_leaf_block_does_not_depend():
    blk = ['struct {', '    int a;', '    int b;', '};']
    assert _block_depends_byval(blk, {'tagOther'}) is False
