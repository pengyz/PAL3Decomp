"""#391 路由 dtor 调用形：source 侧恒 0 实参，不能把门 flags 参数转发。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from ast_transform import rewrite_routed_free_calls


def test_dtor_call_drops_extra_flags_arg():
    code = 'UIFrameContainer_2((UIFrameContainer *)this, nVal1);'
    out = rewrite_routed_free_calls(code, {'UIFrameContainer_2': ('UIFrameContainer', '~UIFrameContainer', 1)})
    assert 'nVal1' not in out
    assert out.rstrip().endswith('->UIFrameContainer::~UIFrameContainer();')


def test_non_dtor_arity_gate_unchanged():
    code = 'Foo((Cls *)this, 1);'
    out = rewrite_routed_free_calls(code, {'Foo': ('Cls', 'Bar', 2)})
    assert out == code
