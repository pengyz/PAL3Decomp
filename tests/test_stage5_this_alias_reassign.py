#!/usr/bin/env python3
"""[#30 C] stage5 `_fix_register_this_alias` 重赋值别名单测（R15）。

病灶：decomp 里 `v2 = this;` 之后 `v2 = (T *)((char *)v2 + 100);`，
      再 `v2->pCullObj`。旧逻辑把整段 `v2->` 改写成 `this->`、把
      `(gbTextureArray *)v2` 改写成 `(gbTextureArray *)this`
      ⇒ 丢掉 +0x64：原始 `ScreenEffectRingNode::Destroy@0x4bf1d0`
      读 `[this+0xA8]`（= m_pGeomRenderEffect），生成码读 `[this+0x44]`。

修：只在**首次重赋值之前**把别名当 this（改写 + 删除冗余 `alias = this;`）；
    重赋值之后原样保留（且保留 `alias = this;` 供后续引用）。

运行：`python3 -m pytest tests/test_stage5_this_alias_reassign.py -q`。

"""
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(os.environ.get('PAL3_REPO', str(Path(__file__).resolve().parent.parent)))
S5_FILE = os.environ.get('S5_FILE', str(REPO / 'pipeline' / 'gen' / 'stages' / 'stage5_fixup.py'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(REPO / 'pipeline' / 'gen'))

_spec = importlib.util.spec_from_file_location('stage5_alias_under_test', S5_FILE)
s5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s5)

_ALIAS_FIX = s5._fix_register_this_alias

# 真实 decomp 形态（asm/pal3/decomp/ScreenEffectRingNode_Destroyint_004bf1d0.json 节选）
_REASSIGNED = """int __thiscall ScreenEffectRingNode::Destroy(ScreenEffectRingNode *this, int nVal)
{
  ScreenEffectRingNode *v2; // edi
  gbRenderInfoObj *v3; // esi
  gbRenderEffect *pCullObj; // ecx

  v2 = this;
  v3 = gbSceneGraph::NewOneRenderObj(gfxMgr->pSceneGraph, this);
  v2 = (ScreenEffectRingNode *)((char *)v2 + 100);
  pCullObj = (gbRenderEffect *)v2->pCullObj;
  v3->pTexArray = (gbTextureArray *)v2;
  return 0;
}
"""

# 别名全程等于 this（无重赋值）——旧行为必须保持不变
_PLAIN = """void __thiscall RoleStatePanel::OnMessage(RoleStatePanel *this, int nMsg)
{
  RoleStatePanel *v1; // esi

  v1 = this;
  v1->m_bVisible = 1;
  v1->m_nIndex = nMsg;
}
"""


def test_alias_reassignment_keeps_offset_read():
    out = _ALIAS_FIX(_REASSIGNED)
    # 重赋值之后的成员访问必须走别名（= this+0x64），不能塌成 this
    assert 'pCullObj = (gbRenderEffect *)v2->pCullObj;' in out
    assert 'pCullObj = (gbRenderEffect *)this->pCullObj;' not in out


def test_alias_reassignment_keeps_offset_cast():
    out = _ALIAS_FIX(_REASSIGNED)
    # `(gbTextureArray *)v2` 同样带 +0x64，不能塌成 `(gbTextureArray *)this`
    assert 'v3->pTexArray = (gbTextureArray *)v2;' in out
    assert '(gbTextureArray *)this' not in out


def test_alias_reassignment_keeps_declaration_and_this_init():
    out = _ALIAS_FIX(_REASSIGNED)
    assert 'v2 = this;' in out, '重赋值之后仍用 v2，`v2 = this;` 不能被删'
    assert 'v2 = (ScreenEffectRingNode *)((char *)v2 + 100);' in out


def test_plain_alias_still_folds_to_this():
    out = _ALIAS_FIX(_PLAIN)
    assert 'this->m_bVisible = 1;' in out
    assert 'this->m_nIndex = nMsg;' in out
    assert 'v1 = this;' not in out, '无重赋值时冗余别名赋值仍应删除'


def test_plain_alias_cast_folds_to_this():
    code = """void __thiscall Foo::Bar(Foo *this)
{
  Foo *v1; // esi

  v1 = this;
  Baz((Baz *)v1);
}
"""
    out = _ALIAS_FIX(code)
    assert 'Baz((Baz *)this);' in out


def test_compound_assignment_also_blocks_folding():
    """`alias += C` 等价于重赋值：其后的 alias 不再等于 this，不可折叠。"""
    code = """void __thiscall Foo::Bar(Foo *this)
{
  char *v1; // esi

  v1 = this;
  v1 += 8;
  v1->field = 1;
}
"""
    out = _ALIAS_FIX(code)
    assert 'v1 = this;' in out
    assert 'v1 += 8;' in out
    assert 'v1->field = 1;' in out
    assert 'this->field' not in out


def test_reassigned_alias_before_reassign_still_folds():
    """重赋值前的合法 this 用法折叠；之后的偏移读取/转换保持原样。"""
    code = """void __thiscall Foo::Bar(Foo *this)
{
  Foo *v2; // edi

  v2 = this;
  v2->member = 1;
  v2 = (Foo *)((char *)v2 + 100);
  v2->other = 2;
  Baz((Bar *)v2);
}
"""
    out = _ALIAS_FIX(code)
    assert 'this->member = 1;' in out
    assert 'v2 = (Foo *)((char *)v2 + 100);' in out
    assert 'v2->other = 2;' in out
    assert 'Baz((Bar *)v2);' in out
    assert 'this->other' not in out
    assert '(Bar *)this' not in out
