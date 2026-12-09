"""#622 fixup 插件骨架单测：配置硬错、on_error 两模式、命中留痕。"""
import json
import os
import sys

sys.path.insert(0, 'pipeline/gen')

import pytest  # noqa: E402

from fixups import registry as R  # noqa: E402


def _reset():
    R.reset_registry()


def _plugin(name, *, on_error='skip', default=False, evidence=None, stage='stage5'):
    R.register(id=name, stage=stage, apply=lambda ctx, code: code + name,
               evidence=evidence if evidence is not None else {'card': '#622'},
               default_enabled=default, on_error=on_error)


def test_unknown_id_in_config_is_hard_error(tmp_path):
    _reset()
    cfg = tmp_path / 'fixups.json'
    cfg.write_text(json.dumps({'plugins': {'nope': {'enabled': True}}}), encoding='utf-8')
    with pytest.raises(R.FixupConfigError):
        R.load_config(str(cfg))


def test_missing_evidence_is_hard_error():
    _reset()
    with pytest.raises(R.FixupConfigError):
        R.register(id='no_ev', stage='stage5', apply=lambda ctx, code: code, evidence={})


def test_on_error_skip_continues(monkeypatch, tmp_path):
    _reset()

    def boom(ctx, code):
        raise RuntimeError('x')
    R.register(id='boom', stage='stage5', apply=boom, evidence={'card': '#622'},
               on_error='skip', default_enabled=True, priority=50)
    _plugin('after', default=True)
    hits_file = tmp_path / 'hits.json'
    code, hits = R.run_plugins('stage5', 'base', None, enabled={'boom': True, 'after': True},
                               hits_path=str(hits_file), write_hits=True)
    assert code == 'baseafter'
    assert hits[0]['error'] and 'RuntimeError' in hits[0]['error']
    assert hits[1]['id'] == 'after'


def test_on_error_fail_closed_raises():
    _reset()

    def boom(ctx, code):
        raise RuntimeError('x')
    R.register(id='boom2', stage='stage5', apply=boom, evidence={'card': '#622'},
               on_error='fail_closed', default_enabled=True)
    with pytest.raises(RuntimeError):
        R.run_plugins('stage5', 'base', None, enabled={'boom2': True}, write_hits=False)


def test_hits_json_written_when_changed(tmp_path):
    _reset()
    _plugin('hit', default=True)
    hits_file = tmp_path / 'hits.json'
    R.run_plugins('stage5', 'base', None, enabled={'hit': True},
                  hits_path=str(hits_file), write_hits=True)
    data = json.loads(hits_file.read_text(encoding='utf-8'))
    assert data['plugins'][0]['id'] == 'hit'
    assert data['plugins'][0]['changed'] is True
    assert data['plugins'][0]['matches'] == 1


def test_disabled_plugin_not_run():
    _reset()
    _plugin('off', default=False)
    code, hits = R.run_plugins('stage5', 'base', None, enabled={'off': False}, write_hits=False)
    assert code == 'base' and hits == []
