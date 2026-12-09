"""N33 空桩判据：违规/豁免/unknown 三态。"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "n33_judge", ROOT / "tools/n33_empty_stub_judge.py")
n33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n33)


class FakePE:
    def __init__(self, buf):
        self.buf = buf

    def read_va(self, va, n=16):
        return self.buf[:n]


def test_iat_thunk_is_violation_not_empty():
    row = {"class": "PAL3VisNode", "symbol": "?EnableShadow@PAL3VisNode@@UAEXXZ",
           "va": "0x5420d8"}
    out = n33.judge_row(row, FakePE(bytes.fromhex("ff256ca25600ff2570a25600ffffffffffffffff")), set())
    assert out["verdict"] == "violation"
    assert out["missing"] == ["empty_window", "other_implementation"]
    assert out["body_window_hex"].startswith("ff256ca25600") and len(out["body_window_hex"]) == 32


def test_ret_imm16_is_pass_with_exemption():
    row = {"class": "RenderTargetNode", "symbol": "RenderTargetNode::nullsub",
           "va": "0x4b7f70"}
    buf = bytes.fromhex("c2040090909090909090909090909090")
    out = n33.judge_row(row, FakePE(buf), set())
    assert out["verdict"] == "pass"
    assert out["checks"] == {
        "address_exists": True, "empty_window": True, "no_other_impl": True}
    assert out["missing"] == []


def test_missing_address_is_unknown():
    row = {"class": "CCBControlWindow",
           "symbol": "?Render@CCBControlWindow@@UAEXXZ", "va": None}
    out = n33.judge_row(row, FakePE(b""), set())
    assert out["verdict"] == "unknown"
    assert out["missing"] == ["address", "empty_window"]
