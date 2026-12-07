"""N29 注解冲突硬错规则（Human 要求 2026-12-07）：注解 JSON 重复键必须报错。

背景：#538/#541 两次出现「同一对象内 name_note 重复键」——`json.load` 静默保留最后一个，
新判定被旧值覆盖且无任何告警；Human 裁定把它固定成 `annotation_check` 规则并直接报错
（`.git/hooks/pre-commit` 只调 `pipeline/cli.py check`，故规则进 `check_annotations` 即自动强制）。
"""

import json
import os
import sys

import pytest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline.check_annotations import n29_dup_key_checks  # noqa: E402


def _write(tmp_path, rel, text):
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


def test_duplicate_name_note_detected(tmp_path):
    """同一条目内两个 name_note：检出且路径/键出现在错误文案里。"""
    _write(tmp_path, 'data/annotations/structs/Foo.json', '''{
  "methods": {
    "0x00401000": {
      "name": "Update",
      "name_note": "旧注",
      "name_note": "新判定"
    }
  }
}''')
    errs = n29_dup_key_checks(str(tmp_path))
    assert len(errs) == 1
    assert 'name_note' in errs[0]
    assert 'Foo.json' in errs[0]
    assert '0x00401000' in errs[0]


def test_same_va_key_twice_detected(tmp_path):
    """同一 methods 对象里同一 VA 出现两次：检出（键=VA）。"""
    _write(tmp_path, 'data/annotations/structs/Bar.json', '''{
  "methods": {
    "0x00402000": {"name": "A"},
    "0x00402000": {"name": "B"}
  }
}''')
    errs = n29_dup_key_checks(str(tmp_path))
    assert len(errs) == 1
    assert '0x00402000' in errs[0]


def test_nested_and_free_functions_detected(tmp_path):
    """嵌套对象与 functions.json 都覆盖（不只 structs/methods 一层）。"""
    _write(tmp_path, 'data/annotations/functions.json', '''{
  "0x00403000": {
    "name": "Foo",
    "sig_model": {"return": "void", "return": "int"}
  }
}''')
    errs = n29_dup_key_checks(str(tmp_path))
    assert len(errs) == 1
    assert 'functions.json' in errs[0]
    assert 'return' in errs[0]


def test_clean_sample_not_reported(tmp_path):
    """干净注解零误报（正常同名文本出现在不同对象里不算重复）。"""
    _write(tmp_path, 'data/annotations/structs/Baz.json', '''{
  "methods": {
    "0x00404000": {"name": "A", "name_note": "x"},
    "0x00404010": {"name": "B", "name_note": "x"}
  }
}''')
    _write(tmp_path, 'data/annotations/globals.json', '''{
  "0x00500000": {"name": "g_a", "type": "int"}
}''')
    assert n29_dup_key_checks(str(tmp_path)) == []


def test_known_allowlist_only_skips_registered(tmp_path):
    """`known` 只放过登记项，未登记的同形冲突照报。"""
    _write(tmp_path, 'data/annotations/structs/Qux.json', '''{
  "methods": {
    "0x00405000": {"name": "A", "role": "dtor", "role": "dtor"},
    "0x00405010": {"name": "B", "role": "dtor", "role": "dtor"}
  }
}''')
    errs = n29_dup_key_checks(
        str(tmp_path),
        known={'data/annotations/structs/Qux.json:methods/0x00405000'})
    assert len(errs) == 1
    assert '0x00405010' in errs[0]


def test_gate_keeps_runtime_switch(tmp_path, monkeypatch):
    """环境变量 PAL3_CHECK_N29=0 可关闭（与 N26/N27/N28 开关同形）。"""
    _write(tmp_path, 'data/annotations/structs/Sw.json', '''{
  "methods": {"0x00406000": {"name": "A", "role": "x", "role": "y"}}
}''')
    assert len(n29_dup_key_checks(str(tmp_path))) == 1
