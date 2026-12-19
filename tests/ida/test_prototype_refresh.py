"""单测：Hex-Rays 原型刷新预扫描（pipeline/ida/prototype_refresh.py）。

守卫：预扫描必须先 mark_dirty 再 decompile；单函数异常不中断；
默认一轮；>1 轮时无变化提前收敛。
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from pipeline.ida.prototype_refresh import refresh_function_types  # noqa: E402


def test_single_pass_refines_callee_and_counts_change():
    types = {0x1000: 'stale', 0x2000: 'stale'}
    calls = []

    def get_type(ea):
        return types.get(ea)

    def mark_dirty(ea):
        calls.append(('mark', ea))

    def decompile(ea):
        calls.append(('decompile', ea))
        if ea == 0x2000:
            types[ea] = 'refined'

    res = refresh_function_types([0x1000, 0x2000],
                                 get_type=get_type, mark_dirty=mark_dirty,
                                 decompile=decompile)
    assert res['rounds'] == 1
    assert res['changed'] == 1
    assert res['changed_last_round'] == [0x2000]
    # 每个函数都是先 mark 再 decompile
    for i, item in enumerate(calls):
        if item[0] == 'mark':
            assert calls[i + 1] == ('decompile', item[1])


def test_second_round_flag_propagates_from_callee_to_caller():
    """若调用者先于被调用者被扫，需要第二轮才能吃到新原型。"""
    types = {0x1000: 'stale', 0x2000: 'stale'}

    def get_type(ea):
        return types.get(ea)

    def mark_dirty(ea):
        pass

    def decompile(ea):
        if ea == 0x2000:
            types[ea] = 'refined'
        elif ea == 0x1000 and types[0x2000] == 'refined':
            types[ea] = 'refined_caller'

    # 一轮：只有 callee 变化（升序会先扫 caller，但此顺序给出 [caller, callee]）
    res1 = refresh_function_types([0x1000, 0x2000],
                                  get_type=get_type, mark_dirty=mark_dirty,
                                  decompile=decompile, max_rounds=1)
    assert res1['rounds'] == 1
    assert res1['changed'] == 1
    assert res1['changed_last_round'] == [0x2000]

    # 重置后两轮：第二轮调用者也吃到新原型
    types = {0x1000: 'stale', 0x2000: 'stale'}
    res2 = refresh_function_types([0x1000, 0x2000],
                                  get_type=get_type, mark_dirty=mark_dirty,
                                  decompile=decompile, max_rounds=2)
    assert res2['rounds'] == 2
    assert res2['changed'] == 2
    assert res2['changed_last_round'] == [0x1000]


def test_exceptions_do_not_abort_scan_and_mark_always_precedes_decompile():
    types = {0x1: 'a', 0x2: 'b', 0x3: 'c'}
    seen = []

    def get_type(ea):
        return types[ea]

    def mark_dirty(ea):
        seen.append(('mark', ea))
        if ea == 0x1:
            raise RuntimeError('mark failed')

    def decompile(ea):
        seen.append(('decompile', ea))
        if ea == 0x1:
            raise RuntimeError('decompile failed')
        if ea == 0x2:
            types[ea] = 'b2'

    res = refresh_function_types([0x1, 0x2, 0x3],
                                 get_type=get_type, mark_dirty=mark_dirty,
                                 decompile=decompile)
    assert res['rounds'] == 1
    assert res['changed'] == 1
    assert res['changed_last_round'] == [0x2]
    assert ('decompile', 0x3) in seen
    assert seen.index(('mark', 0x1)) < seen.index(('decompile', 0x1))
    assert seen.index(('mark', 0x3)) < seen.index(('decompile', 0x3))


def test_no_change_stops_early():
    types = {0x1: 'a', 0x2: 'b'}
    res = refresh_function_types(
        [0x1, 0x2],
        get_type=lambda ea: types[ea],
        mark_dirty=lambda ea: None,
        decompile=lambda ea: None,
        max_rounds=5,
    )
    assert res['rounds'] == 1
    assert res['changed'] == 0
    assert res['changed_last_round'] == []
