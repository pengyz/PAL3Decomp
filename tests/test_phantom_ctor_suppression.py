"""#566 幻影 ctor 抑制的两判据单测。"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "gen"))
from pipeline.gen.stages.emit_headers import _phantom_ctor_should_skip


def test_suppress_when_ctor_and_no_body():
    assert _phantom_ctor_should_skip('UIWnd', 'UIWnd', '0x00445aa0', {'0x00445b40'})


def test_keep_when_body_exists():
    assert not _phantom_ctor_should_skip('CCBStage', 'CCBStage', '0x0051d710', {'0x51d710'})


def test_keep_non_ctor_even_without_body():
    assert not _phantom_ctor_should_skip('OnMessage', 'UIWnd', '0x00445d10', set())


def test_keep_bad_addr():
    assert not _phantom_ctor_should_skip('UIWnd', 'UIWnd', '', {'0x1'})
