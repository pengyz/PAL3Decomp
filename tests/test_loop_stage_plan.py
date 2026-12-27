"""Loop stage planning: codegen defers post gates until after probe (2026-12-27)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pipeline import cli  # noqa: E402


def test_full_loop_defers_codegen_post_until_after_probe():
    stages = cli._normalize_loop_stages(cli.LOOP_ORDER)
    assert stages.index('codegen') < stages.index('probe') < stages.index('codegen-post')
    assert cli._loop_stage_args('codegen', stages) == ['all', '--defer-post']


def test_codegen_alone_keeps_self_verifying_internal_probe():
    stages = cli._normalize_loop_stages(['codegen'])
    assert 'probe' not in stages
    assert cli._loop_stage_args('codegen', stages) == ['all']


def test_partial_codegen_probe_gets_post_stage():
    stages = cli._normalize_loop_stages(['codegen', 'probe'])
    assert stages == ['codegen', 'probe', 'codegen-post']
    assert cli._loop_stage_args('codegen', stages) == ['all', '--defer-post']


def test_probe_before_codegen_does_not_defer():
    stages = cli._normalize_loop_stages(['probe', 'codegen'])
    assert stages == ['probe', 'codegen']
    assert cli._loop_stage_args('codegen', stages) == ['all']


def test_skip_ida_eligibility_requires_validation_stage():
    assert cli._loop_skip_ida_eligible(cli.LOOP_ORDER)
    assert not cli._loop_skip_ida_eligible(['apply', 'export'])
    assert not cli._loop_skip_ida_eligible(['codegen'])
    assert not cli._loop_skip_ida_eligible(['probe', 'match'])


def test_loop_codegen_env_defaults_to_parallel(monkeypatch):
    monkeypatch.delenv('CODEGEN_JOBS', raising=False)
    env = cli._loop_stage_env('codegen')
    assert env['CODEGEN_JOBS'] == str(max(1, min(4, os.cpu_count() or 1)))
    assert cli._loop_stage_env('probe') is None
    assert cli._loop_stage_env('codegen', {'CODEGEN_JOBS': '2'}) is None
