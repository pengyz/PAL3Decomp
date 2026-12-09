"""fixup 插件注册表（#622 骨架）。"""
from __future__ import annotations

import json
import os
import tempfile
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
_ANN_DIR = os.path.dirname(_HERE)  # pipeline/gen
REPO_ROOT = os.path.dirname(os.path.dirname(_ANN_DIR))
FIXUPS_DIR = _HERE
DEFAULT_CONFIG = os.path.join(FIXUPS_DIR, 'fixups.json')
HITS_PATH = os.path.join(REPO_ROOT, 'data', 'status', 'fixup_hits.json')


class FixupConfigError(ValueError):
    """配置与注册表不一致（未知 id / 缺 evidence / 未知 stage）。"""


@dataclass
class Plugin:
    id: str
    stage: str
    apply: Callable[..., str]
    evidence: Dict
    default_enabled: bool = False
    priority: int = 100
    layer: str = 'C'
    applies_when: Optional[Callable[..., bool]] = None
    on_error: str = 'skip'          # 'skip' | 'fail_closed'
    tests: Tuple[str, ...] = field(default_factory=tuple)


REGISTRY: Dict[str, Plugin] = {}
_STAGES = ('stage3', 'stage4', 'stage5')


def _add(id, stage, apply, evidence, default_enabled, priority, layer,
         applies_when, on_error, tests):
    if id in REGISTRY:
        raise FixupConfigError('duplicate fixup id: %s' % id)
    if stage not in _STAGES:
        raise FixupConfigError('unknown stage %r for fixup %s' % (stage, id))
    if on_error not in ('skip', 'fail_closed'):
        raise FixupConfigError('on_error must be skip|fail_closed: %s' % id)
    if not evidence:
        raise FixupConfigError('fixup %s 缺 evidence' % id)
    REGISTRY[id] = Plugin(id=id, stage=stage, apply=apply, evidence=evidence,
                          default_enabled=default_enabled, priority=priority,
                          layer=layer, applies_when=applies_when,
                          on_error=on_error, tests=tuple(tests))
    return apply


def register(*, id, stage, apply=None, evidence, default_enabled=False, priority=100,
             layer='C', applies_when=None, on_error='skip', tests=()):
    """装饰器（apply=None）或直接注册；重复 id 硬错。"""
    if apply is not None:
        return _add(id, stage, apply, evidence, default_enabled, priority, layer,
                    applies_when, on_error, tests)

    def _decorate(fn):
        _add(id, stage, fn, evidence, default_enabled, priority, layer,
             applies_when, on_error, tests)
        return fn
    return _decorate


def reset_registry():
    REGISTRY.clear()


def load_config(path: Optional[str] = None) -> Dict[str, bool]:
    """读 fixups.json（唯一开关面）。

    - 未知 id、缺 evidence、未知 stage ⇒ FixupConfigError（硬错）
    - 返回 {id: enabled}，未登记的插件不出现在结果里
    """
    path = path or DEFAULT_CONFIG
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        cfg = json.load(f)
    plugins = cfg.get('plugins') or {}
    enabled: Dict[str, bool] = {}
    for pid, entry in plugins.items():
        plugin = REGISTRY.get(pid)
        if plugin is None:
            raise FixupConfigError('unknown fixup id in config: %s' % pid)
        if not plugin.evidence:
            raise FixupConfigError('fixup %s 缺 evidence' % pid)
        if plugin.stage not in _STAGES:
            raise FixupConfigError('unknown stage for fixup %s' % pid)
        enabled[pid] = bool(entry.get('enabled', plugin.default_enabled))
    return enabled


def _write_hits(stage: str, hits: list, path: str = HITS_PATH) -> None:
    payload = {'stage': stage, 'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
               'plugins': hits}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def run_plugins(stage: str, code: str, ctx=None, enabled: Optional[Dict[str, bool]] = None,
                hits_path: Optional[str] = None, write_hits: bool = True):
    """按 stage/priority 顺序跑插件；返回 (code, hits)。

    - enabled=None ⇒ 读 DEFAULT_CONFIG
    - apply 抛异常：on_error='skip' 记录后继续；'fail_closed' 直接向上抛
    - 命中数按「改前 != 改后」计；无命中不写盘
    """
    enabled = load_config() if enabled is None else enabled
    hits = []
    for plugin in sorted(REGISTRY.values(), key=lambda p: (p.priority, p.id)):
        if plugin.stage != stage:
            continue
        if not enabled.get(plugin.id, plugin.default_enabled):
            continue
        hit = {'id': plugin.id, 'stage': plugin.stage, 'layer': plugin.layer,
               'matches': 0, 'changed': False, 'error': None}
        try:
            if plugin.applies_when is not None and not plugin.applies_when(ctx):
                hits.append(hit)
                continue
            before = code
            code = plugin.apply(ctx, code)
            hit['changed'] = code != before
            hit['matches'] = 1 if hit['changed'] else 0
        except Exception as exc:  # noqa: BLE001 - 插件隔离边界
            hit['error'] = '%s: %s' % (type(exc).__name__, exc)
            hits.append(hit)
            if plugin.on_error == 'fail_closed':
                raise
            continue
        hits.append(hit)
    if write_hits and hits:
        _write_hits(stage, hits, hits_path or HITS_PATH)
    return code, hits
