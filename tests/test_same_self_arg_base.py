import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
for p in ("pipeline/gen", "pipeline", "."):
    sys.path.insert(0, str(ROOT / p))

from stages import stage3_cleanup as s3
from stages import stage1_structural, stage2_semantic, stage4_substitution


class SameSelfArgBaseTests(unittest.TestCase):
    def setUp(self):
        self._store = s3.store
        s3.store = SimpleNamespace(game_classes=set(), struct_bases={
            'gbParticleEffect': {'gbVisNode': 0},
            'gbVisNode': {'gbNBTreeNode': 0},
            'gbNBTreeNode': {'gbChain1DNode': 0},
            'NonZero': {'Inner': 4},
        })

    def tearDown(self):
        s3.store = self._store

    def test_exact(self):
        self.assertTrue(s3._same_self_arg(['this->p', '0'], 'this->p'))

    def test_offset_zero_base_holder(self):
        self.assertTrue(s3._same_self_arg(
            ['this->m_pParticleEffect', '0'],
            'this->m_pParticleEffect->gbChain1DNode',
            'gbParticleEffect'))

    def test_nonzero_base_rejected(self):
        self.assertFalse(s3._same_self_arg(
            ['this->p', '0'], 'this->p->Inner', 'NonZero'))

    def test_address_of_zero_base_and_cast(self):
        self.assertTrue(s3._same_self_arg(
            ['this->p', '0'], '&this->p->gbChain1DNode', 'gbParticleEffect'))
        self.assertTrue(s3._same_self_arg(
            ['this->p', '0'], '(gbChain1DNode *)this->p', 'gbParticleEffect'))
        self.assertFalse(s3._same_self_arg(
            ['this->p', '0'], '(NonZero *)this->p', 'gbParticleEffect'))

    def test_stage4_base_suffix_does_not_see_ancestor_chain_receiver(self):
        # 回归：stage3 用 raw obj `&this->p->gbChain1DNode` 时 stage4 会重写成
        # `&*(_DWORD *)this->p->Update()`（C2440）；用 self 实参后应为 `this->p->Update()`。
        sys.path.insert(0, str(ROOT / 'pipeline/gen'))
        from stages.transform import make_context
        decomp = {
            'decompiled_c': '''void RenderTargetNode::UpdateParticleEffect(int nVal)
{
  (*(void (__thiscall **)(gbParticleEffect *))(*(_DWORD *)&this->m_pParticleEffect->gbChain1DNode + 20))(this->m_pParticleEffect);
}'''
        }
        code = decomp['decompiled_c']
        ctx = make_context('RenderTargetNode', 'UpdateParticleEffect', sig='void __thiscall(int)')
        # 只走 stage1-4 的文字变换；避免依赖真实 store 的其他数据
        for fn in (stage1_structural, stage2_semantic, s3, stage4_substitution):
            code = fn.run(code, ctx)
        self.assertIn('this->m_pParticleEffect->Update();', code)
        self.assertNotIn('&*(_DWORD *)', code)


if __name__ == '__main__':
    unittest.main()
