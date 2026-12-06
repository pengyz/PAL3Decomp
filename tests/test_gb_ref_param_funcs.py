"""#500 `_GB_REF_PARAM_FUNCS` 单一真源（2026-12-06）。

历史：tables.py 硬编码 34 键 + ref_params._build_ref_tables() 从 registry 派生；
stage3/stage5 从 tables 导入的符号从未被消费，派生表才是运行期真源。
本测锁定：①tables 不再定义该符号、stage 不再导入；②分叉键处置（裸键出表、
限定键入表）；③行为面（限定 Translate 剥 &、裸 Translate 不动、双载 Rotate 选位）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from pipeline.gen import tables as T
from pipeline.gen.ref_params import _GB_REF_PARAM_FUNCS as F
from pipeline.gen.stages.stage5_fixup import _fix_ref_params


def test_single_source_no_legacy_symbol():
    assert not hasattr(T, '_GB_REF_PARAM_FUNCS')
    import pipeline.gen.stages.stage3_cleanup as s3
    import pipeline.gen.stages.stage5_fixup as s5
    assert not hasattr(s3, '_GB_REF_PARAM_FUNCS')
    assert not hasattr(s5, '_GB_REF_PARAM_FUNCS')


def test_forked_bare_keys_out_qualified_in():
    # A-B 的 6 个裸键：派生表因反证据/多载异型不入表
    for k in ('Translate', 'Scale', 'LeftTranslate', 'RightTranslate',
              'IsColSphere', 'IsColTriangle'):
        assert k not in F
    # 对应限定键在表且 ref 位正确
    assert F['gbMatrixStack::Translate'] == {1: {0: 'struct gbVec3D'}}
    assert F['gbRay::IsColTriangle'][3] == {0: 'struct gbVec3D',
                                            1: 'struct gbVec3D',
                                            2: 'struct gbVec3D'}


def test_qualified_translate_strips_amp():
    src = 'obj->gbMatrixStack::Translate(&v);'
    assert _fix_ref_params(src, None) == 'obj->gbMatrixStack::Translate(v);'


def test_bare_translate_untouched_and_rotate_arity():
    src = 'obj->Translate(&v);'
    assert _fix_ref_params(src, None) == src
    a = 'obj->gbMatrixStack::Rotate(&v, &q);'
    assert _fix_ref_params(a, None) == 'obj->gbMatrixStack::Rotate(&v, q);'
