"""V5 汇编差分工具的归一等价性单测（不依赖外部编译）。"""
import importlib.util
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('asmv5', os.path.join(REPO, 'tools', 'asm_v5_diff.py'))
asmv5 = importlib.util.module_from_spec(spec)
sys.modules['asmv5'] = asmv5
spec.loader.exec_module(asmv5)


def test_symbol_and_address_equivalents():
    assert asmv5.norm_operand('?CleanupInstances@PalScript@@QAEXXZ', 'call') == '@ADDR'
    assert asmv5.norm_operand('ADDR_0055F9CB', 'push') == '@ADDR'
    assert asmv5.norm_operand('0x0055f9cb', 'mov') == '@ADDR'


def test_stack_slot_named_and_plain_are_equal():
    a = asmv5.norm_operand('_nval1$[esp-4]', 'mov')
    b = asmv5.norm_operand('[esp+4]', 'mov')
    assert a == b == '[esp+@ADDR]'


def test_small_immediate_not_masked():
    assert asmv5.norm_operand('18', 'mov') == '18'
    assert asmv5.norm_operand('0x18', 'mov') == '24'


def test_ret_immediate_kept():
    assert asmv5.norm_operand('4', 'ret') == '4'
    assert asmv5.norm_operand('0x4', 'ret') == '4'


def test_compare_buckets():
    truth = {'?A@@QAEXXZ': [('mov', 'eax'), ('ret', '')],
             '?B@@QAEXXZ': [('mov', 'eax'), ('call', '@ADDR'), ('ret', '')]}
    cg = {'?A@@QAEXXZ': [('mov', 'eax'), ('ret', '')],
          '?B@@QAEXXZ': [('mov', 'eax'), ('call', '@ADDR'), ('ret', '')]}
    res = asmv5.compare(truth, cg)
    assert res['stats']['same'] == 2

    cg2 = {'?A@@QAEXXZ': [('mov', 'eax'), ('push', 'ebx'), ('ret', '')],
           '?B@@QAEXXZ': [('mov', 'eax'), ('call', '@ADDR'), ('ret', '')]}
    res2 = asmv5.compare(truth, cg2)
    assert res2['stats']['diff'] == 1 and res2['stats']['same'] == 1

    res3 = asmv5.compare(truth, {})
    assert res3['stats']['missing'] == 2
