"""0x01894970: CD 根路径缓冲必须是可变 char[260]，不能是 1 字节 BYTE 常量。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_cd_drive_path_annotation_is_char_260():
    globals_data = json.loads((ROOT / 'data/annotations/globals.json').read_text(encoding='utf-8'))
    entry = globals_data['0x01894970']
    assert entry['name'] == 'g_cdDrivePath'
    assert entry['type'] == 'CHAR[260]'
    assert entry['category'] == 'game_state'
    assert 'ev_0476' in entry.get('source', '')
