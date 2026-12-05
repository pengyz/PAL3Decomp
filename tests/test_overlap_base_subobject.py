import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))

from check_annotations import _member_at_or_nested  # noqa: E402

STRUCTS = {
    'Base': {
        'binary_size': 0x100,
        'known_members': {
            '0x0': {'name': 'm_flags', 'type': 'int'},
            '0x10': {'name': 'm_owner', 'type': 'unsigned long'},
        },
    },
    'Derived': {
        'binary_size': 0x200,
        'bases': [{'name': 'Base', 'offset': 0}],
        'known_members': {
            '0x150': {'name': 'm_extra', 'type': 'int'},
        },
    },
}


def test_base_subobject_member_explains():
    # 别名落在 Base 子对象 +0x10，Base 在该偏移有成员 => 可由 Derived.m_owner 解释
    assert _member_at_or_nested(STRUCTS, 'Derived', 0x10) is True


def test_base_subobject_padding_not_explained():
    # 落在 Base 子对象区间 +0x20，但 Base 无成员（padding/未建模）=> 照报
    assert _member_at_or_nested(STRUCTS, 'Derived', 0x20) is False


def test_direct_member_explained():
    assert _member_at_or_nested(STRUCTS, 'Derived', 0x150) is True


def test_unknown_cls_not_explained():
    assert _member_at_or_nested(STRUCTS, 'Nope', 0x0) is False
