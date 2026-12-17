"""fixup 插件骨架（#622）：配置驱动开关 + 命中留痕 + 隔离失败语义。

设计见 docs/specs/2026-12-09-fixup-plugin-design.md。首版只提供接口与调度，
不迁移任何既有 pass；默认配置全关 ⇒ 接入后生成树与接入前逐字节相同。
"""
from .registry import (FixupConfigError, Plugin, REGISTRY, flush_hits, load_config,
                       plugin_data, register, reset_registry, run_one, run_plugins,
                       HITS_PATH)

from . import plugins as _plugins  # noqa: F401 - 注册骨架插件

__all__ = ['FixupConfigError', 'Plugin', 'REGISTRY', 'flush_hits', 'load_config',
           'plugin_data', 'register', 'reset_registry', 'run_one', 'run_plugins',
           'HITS_PATH']
