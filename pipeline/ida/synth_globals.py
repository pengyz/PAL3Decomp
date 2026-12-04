"""注解合成全局条目（N423）：纯函数，供 export_full 与单测共用。"""


def _synth_global_entries(ann_data):
    """返回 [(注解键, 地址, 名字, 类型)]；仅 synthesize=true 且类型非 skip/exclude。"""
    out = []
    for _a_s, _info in (ann_data or {}).items():
        if not isinstance(_info, dict):
            continue
        _t = str(_info.get('type') or '')
        if _t in ('', 'skip', 'exclude') or not _info.get('synthesize'):
            continue
        try:
            _addr = int(_a_s, 16) if isinstance(_a_s, str) else int(_a_s, 0)
        except Exception:
            continue
        out.append((_a_s, _addr, str(_info.get('name') or ''), _t))
    return out
