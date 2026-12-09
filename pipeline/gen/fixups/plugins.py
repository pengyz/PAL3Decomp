"""骨架插件定义（#622）。默认全关，不改变生成结果。"""
from .registry import register


@register(id='_skeleton_noop', stage='stage5',
          evidence={'card': '#622', 'doc': 'docs/specs/2026-12-09-fixup-plugin-design.md'},
          default_enabled=False, priority=900, layer='C')
def _skeleton_noop(ctx, code):
    """空插件：只用于验证 registry/trace/开关链路。"""
    return code


# ---- #628 三个真实迁移（数据在 fixups.json，pass 实现在 stage5_fixup）----
from .registry import plugin_data


@register(id='c2664_named_calls', stage='stage5',
          evidence={'card': '#628', 'from': 'stage5_fixup._C2664_RULES',
                    'doc': 'docs/specs/2026-12-09-fixup-plugin-design.md'},
          default_enabled=True, priority=5330, layer='C', hook_only=True)
def c2664_named_calls(ctx, code):
    try:
        from gen.stages import stage5_fixup as s
    except ImportError:
        import stage5_fixup as s
    raw = (plugin_data('c2664_named_calls', {}) or {}).get('rules') or {}
    rules = {}
    for k, v in raw.items():
        if isinstance(v, list) and v and isinstance(v[0], int):
            rules[k] = (v[0], v[1])
        else:
            rules[k] = [(i, kind) for i, kind in v]
    return s._fix_c2664_named_calls_impl(code, rules)


@register(id='dword_member_addr_561', stage='stage5',
          evidence={'card': '#628', 'from': 'stage5_fixup._fix_561_dword_member_addr',
                    'doc': 'docs/specs/2026-12-09-fixup-plugin-design.md'},
          default_enabled=True, priority=5322, layer='C', hook_only=True)
def dword_member_addr_561(ctx, code):
    try:
        from gen.stages import stage5_fixup as s
    except ImportError:
        import stage5_fixup as s
    return s._fix_561_dword_member_addr_impl(code)


@register(id='ptr_return_funcs', stage='stage5',
          evidence={'card': '#628', 'from': 'stage5_fixup._PTR_RETURN_FUNCS',
                    'doc': 'docs/specs/2026-12-09-fixup-plugin-design.md'},
          default_enabled=True, priority=5320, layer='C', hook_only=True)
def ptr_return_funcs(ctx, code):
    # 纯数据插件：数据由 plugin_data('ptr_return_funcs') 读取，pass 本体不改 code
    return code
