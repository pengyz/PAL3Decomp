"""骨架插件定义（#622）。默认全关，不改变生成结果。"""
from .registry import register


@register(id='_skeleton_noop', stage='stage5',
          evidence={'card': '#622', 'doc': 'docs/specs/2026-12-09-fixup-plugin-design.md'},
          default_enabled=False, priority=900, layer='C')
def _skeleton_noop(ctx, code):
    """空插件：只用于验证 registry/trace/开关链路。"""
    return code
