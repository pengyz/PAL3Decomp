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

def test_icf_shared_slot_keeps_raw_call():
    """同址多槽名（CEffObj 0x401800）不能按 methods 名映射到错误槽号。"""
    s3._VTBL_INDEX = None
    idx = s3._load_vtbl_index()
    by = idx['by_addr'].get('0x0056f62c', {})
    # CEffObj slots 3/4/6/13 share 0x401800; 10/14 share 0x4c0510.
    for i in (3, 4, 6, 10, 13, 14):
        assert i not in by, (i, by.get(i))
    # 唯一槽仍可映射（slot 1 Create / slot 8 OnTest）
    assert by.get(1) == 'Create'
    assert by.get(8) == 'OnTest'

def test_zero_arg_thiscall_fnptr_cast_becomes_fastcall():
    from pipeline.gen.stages import stage3_cleanup as s3
    src = '(*(void (__thiscall **)(CEffObj *))(*(_DWORD *)*p + 52))(*p);'
    out = s3._promote_thiscall_fnptr_casts_to_fastcall(src)
    assert '__fastcall **' in out
    src2 = '(*(void (__thiscall **)(CEffObj *, int))(*(_DWORD *)*p + 52))(*p, 1);'
    out2 = s3._promote_thiscall_fnptr_casts_to_fastcall(src2)
    assert '__fastcall' not in out2
    # 非内联调用位（赋值/比较）不得改型
    src3 = 'v = (void (__thiscall **)(char *))p;'
    assert '__fastcall' not in s3._promote_thiscall_fnptr_casts_to_fastcall(src3)
    src4 = 'if ((int (__fastcall *)(CCBSystem *))a2 == f) { }'
    assert s3._promote_thiscall_fnptr_casts_to_fastcall(src4) == src4
    # cast 后紧跟操作数括号但不是内联调用（前面无 *）也不得改型
    src5 = 'v = (void (__thiscall **)(char *))(p);'
    assert '__fastcall' not in s3._promote_thiscall_fnptr_casts_to_fastcall(src5)
