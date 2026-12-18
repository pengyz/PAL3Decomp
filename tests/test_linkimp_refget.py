"""batch-link-imp: gbGfxManager reference-return getters used as memcpy source."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'pipeline', ROOT / 'pipeline' / 'gen', ROOT / 'pipeline' / 'gen' / 'stages'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import stage5_fixup  # noqa: E402


def test_wraps_world_and_view_matrix_calls():
    code = (
        "qmemcpy(v89, (((gbGfxManager *)gfxMgr))->gbGfxManager::GetWorldMatrix(), sizeof(v89));\n"
        "  qmemcpy(v89, (((gbGfxManager *)gfxMgr))->gbGfxManager::GetViewMatrix(), sizeof(v89));\n"
    )
    out = stage5_fixup._fix_linkimp_refget_addr(code)
    assert "&((((gbGfxManager *)gfxMgr))->gbGfxManager::GetWorldMatrix())" in out
    assert "&((((gbGfxManager *)gfxMgr))->gbGfxManager::GetViewMatrix())" in out


def test_idempotent():
    code = "x = qmemcpy(v, (((gbGfxManager *)g))->gbGfxManager::GetWorldMatrix(), 64);\n"
    once = stage5_fixup._fix_linkimp_refget_addr(code)
    twice = stage5_fixup._fix_linkimp_refget_addr(once)
    assert once == twice
    assert once.count('&(') == 1


def test_does_not_touch_gbcamera_or_non_memcpy():
    code = (
        "gbMatrix4 *m = cam->gbCamera::GetViewMatrix();\n"
        "memcpy(dst, (((gbGfxManager *)g))->gbGfxManager::GetWorldMatrix(), 64);\n"
    )
    out = stage5_fixup._fix_linkimp_refget_addr(code)
    assert "cam->gbCamera::GetViewMatrix()" in out
    assert "memcpy(dst, &((((gbGfxManager *)g))->gbGfxManager::GetWorldMatrix()), 64)" in out
