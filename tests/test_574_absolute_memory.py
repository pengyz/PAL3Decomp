"""#574 绝对地址伪名规则：MEMORY[addr]=v 保留，_E68(x) 绝对调用改写已退役（ev_0490）。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline', 'gen'))
from stages import stage5_fixup


def _run(code, **env):
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        return stage5_fixup._fix_574_absolute_memory(code, None)
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_memory_store_default_enabled():
    out = _run('    MEMORY[0x44] = v3;')
    assert out.strip() == '*(_DWORD *)(0x44) = v3;'


def test_abs_call_retired_untouched():
    # `_E68(this)` in CEffMgr::CreateEffect is a misnamed 0x4ceaf0 call recovered as
    # CEffMgr::ReleaseAllEffects at annotation level; never rewrite `_E<hex>` to 0xE<hex>.
    assert _run('_E68(this);') == '_E68(this);'


def test_disable_env_identity():
    code = 'MEMORY[0x44] = v3; _E68(this);'
    assert _run(code, PAL3_DISABLE_574_ABS='1') == code
