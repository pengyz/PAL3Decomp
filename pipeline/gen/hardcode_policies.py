"""管线硬编码策略表（#246）。

唯一读点：`pipeline/gen/hardcode_policies.json`。
只收「名字/类型覆盖」这类必须跨卡共享、且需要证据说明的规则；
代码侧按通用匹配执行，不再出现具体类名/类型名字面量。
"""
import json
import os

_PATH = os.path.join(os.path.dirname(__file__), 'hardcode_policies.json')
_CACHE = None


def load():
    global _CACHE
    if _CACHE is None:
        with open(_PATH, encoding='utf-8') as f:
            _CACHE = json.load(f)
    return _CACHE


def type_aliases():
    return {e['from']: e['to'] for e in load().get('type_aliases', [])}


def pmf_cast_rule():
    for e in load().get('call_arg_casts', []):
        if e.get('rule') == 'pmf_address_to_int_param':
            return e
    return None


def bitcast_rule(name):
    """按名取位面转换规则（#519）。缺条目或 enabled=false ⇒ None。"""
    for e in load().get('bitcast_rules', []):
        if e.get('rule') == name and e.get('enabled', True):
            return e
    return None


def text_pass(name):
    """按名取文本变换开关（#528）。缺条目或 enabled=false ⇒ None。"""
    for e in load().get('text_passes', []):
        if e.get('rule') == name and e.get('enabled', True):
            return e
    return None
