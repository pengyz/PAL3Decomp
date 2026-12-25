import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
for _p in (str(_REPO), str(_REPO / 'pipeline' / 'gen'), str(_REPO / 'pipeline' / 'gen' / 'stages')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

"""vtables.json 槽数回填回归测试。

当 export 的 ida_structs.json 不含 vtbl_ 结构时，_load_vtbl_index 仍应从
asm/pal3/vtables.json 取得二进制侧槽数（槽名由注解 by_addr 提供）。
"""
from pipeline.gen.stages import stage3_cleanup as s3


def test_vtbl_json_slot_backfill_for_annotated_class():
    s3._VTBL_INDEX = None
    idx = s3._load_vtbl_index()
    addr = idx['class_addr'].get('UIWnd')
    assert addr, 'UIWnd 应有 vtables 注解'
    members = idx['idb_members'].get(addr)
    assert members is not None, 'IDB 无 vtbl_ 导出时应由 vtables.json 回填槽数'
    assert len(members) >= 7


def test_vtbl_json_subtable_slice_for_secondary_vtable():
    s3._VTBL_INDEX = None
    idx = s3._load_vtbl_index()
    addr = idx['class_addr'].get('CEffSParticle')
    assert addr
    members = idx['idb_members'].get(addr)
    assert members is not None, '次级 vtable 地址落在连续表中间时应按偏移切片回填'
    assert len(members) >= 15
