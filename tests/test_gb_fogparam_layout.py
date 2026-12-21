"""gbFogParam / gbGfxManager 头布局回归（2026-12-21，ev_0489）。

病灶：include/gbengine/gbGfxManager.h 的 gbFogParam 是陈旧布局
（enable, color, start, end, density, mode, reserved[7]），与注解/PDB/二进制不符；
且 gbClearParam 多一个 flags 字段（20B vs 注解/PDB 16B）→ gbGfxManager 全部后续成员 +4
漂移；#760 删 _pad5EC[4] 只是补偿该 +4，修正 gbClearParam 后必须补回 tail pad，
否则 sizeof 0x5EC ≠ PDB/IDB 0x5F0。

二进制真值：
* 0x41f497: `cmpl $0x1,0x598(%edx)` (FogParam.type @ gfxMgr+0x598 = FogParam+0x00)
* 0x41f520..0x41f539: start/end/density 读 [gfxMgr+0x5B0/+0x5B4/+0x5B8]
  = FogParam+0x18/+0x1C/+0x20
* 注解 data/annotations/structs/gbFogParam.json: type@0, color@4, mode@0x14,
  start@0x18, end@0x1c, density@0x20, plane@0x24, binary_size=52
* data/pdb/pdb_export.json gbFogParam size 52 同偏移；gbGfxManager 1520 / _D3D 2288

两层：
* A. 注解层（秒级）：注解与 PDB 字段/偏移/尺寸一致；头文本无陈旧 enable/reserved[7]。
* B. 编译器裁判（MSVC6/wine）：真实头上 sizeof/offsetof 静态断言编译通过。
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CL = PROJECT_ROOT / 'tools' / 'compilers' / 'msvc6.0' / 'Bin' / 'CL.EXE'
HAVE_CL = os.path.exists(str(CL))

FOG_LAYOUT = {
    'type': 0x00,
    'color': 0x04,
    'mode': 0x14,
    'start': 0x18,
    'end': 0x1c,
    'density': 0x20,
    'plane': 0x24,
}


def _ann(cls):
    return json.loads((PROJECT_ROOT / 'data' / 'annotations' / 'structs' / ('%s.json' % cls))
                      .read_text(encoding='utf-8'))


def test_annotation_layout():
    d = _ann('gbFogParam')
    assert d.get('binary_size') == 52
    km = d['known_members']
    got = {m['name']: int(off, 16) for off, m in km.items()}
    assert got == FOG_LAYOUT, got


def test_pdb_layout_agrees():
    pdb = json.loads((PROJECT_ROOT / 'data' / 'pdb' / 'pdb_export.json')
                     .read_text(encoding='utf-8'))
    cls = {c['name']: c for c in pdb['classes']}
    fog = cls['gbFogParam']
    assert fog['size'] == 52
    got = {m['name']: m['offset'] for m in fog['data_members']}
    assert got == FOG_LAYOUT, got
    assert cls['gbGfxManager']['size'] == 1520
    assert cls['gbGfxManager_D3D']['size'] == 2288
    fogm = {m['name']: m['offset'] for m in cls['gbGfxManager']['data_members']}
    assert fogm['FogParam'] == 0x598, fogm


def test_header_text_layout():
    h = (PROJECT_ROOT / 'include' / 'gbengine' / 'gbGfxManager.h').read_text(encoding='utf-8')
    fog = h.split('struct gbFogParam {', 1)[1].split('};', 1)[0]
    assert 'int type;' in fog
    assert 'enable' not in fog
    assert 'reserved[7]' not in fog
    assert 'float plane[4];' in fog
    clear = h.split('struct gbClearParam {', 1)[1].split('};', 1)[0]
    assert 'unsigned int flags;' not in clear
    assert 'unsigned int clearflag;' in clear


_PROBE = r'''
#include <stddef.h>
#include "gbengine/gbGfxManager.h"

typedef char chk_fog_size[(sizeof(gbFogParam) == 52) ? 1 : -1];
typedef char chk_fog_type[(offsetof(gbFogParam, type) == 0x00) ? 1 : -1];
typedef char chk_fog_color[(offsetof(gbFogParam, color) == 0x04) ? 1 : -1];
typedef char chk_fog_mode[(offsetof(gbFogParam, mode) == 0x14) ? 1 : -1];
typedef char chk_fog_start[(offsetof(gbFogParam, start) == 0x18) ? 1 : -1];
typedef char chk_fog_end[(offsetof(gbFogParam, end) == 0x1c) ? 1 : -1];
typedef char chk_fog_density[(offsetof(gbFogParam, density) == 0x20) ? 1 : -1];
typedef char chk_fog_plane[(offsetof(gbFogParam, plane) == 0x24) ? 1 : -1];
typedef char chk_clear_size[(sizeof(gbClearParam) == 16) ? 1 : -1];
typedef char chk_mgr_size[(sizeof(gbGfxManager) == 0x5f0) ? 1 : -1];
typedef char chk_mgr_fog[(offsetof(gbGfxManager, FogParam) == 0x598) ? 1 : -1];
typedef char chk_mgr_start[(offsetof(gbGfxManager, FogParam) + 0x18 == 0x5b0) ? 1 : -1];
typedef char chk_mgr_end[(offsetof(gbGfxManager, FogParam) + 0x1c == 0x5b4) ? 1 : -1];
typedef char chk_mgr_density[(offsetof(gbGfxManager, FogParam) + 0x20 == 0x5b8) ? 1 : -1];
typedef char chk_mgr_d3d_size[(sizeof(gbGfxManager_D3D) == 0x8f0) ? 1 : -1];
'''


def _compile_probe(src):
    d = tempfile.mkdtemp(prefix='fogparam_layout_')
    cpp = os.path.join(d, 'probe.cpp')
    Path(cpp).write_text(src, encoding='utf-8')
    includes = ['/I' + str(PROJECT_ROOT / 'include'),
                '/I' + str(PROJECT_ROOT / 'pal3' / 'src'),
                '/I' + str(PROJECT_ROOT / 'tools' / 'compilers' / 'msvc6.0' / 'Include'),
                '/I' + str(PROJECT_ROOT / 'tools' / 'vc6' / 'Include')]
    cmd = ['wine', 'Z:' + str(CL).replace('/', '\\'), '/nologo', '/TP', '/c',
           '/W0', '/O2', '/MT'] + includes + \
          ['/Fo' + 'Z:' + os.path.join(d, 'probe.obj').replace('/', '\\'),
           'Z:' + cpp.replace('/', '\\')]
    r = subprocess.run(cmd, capture_output=True, text=True, errors='replace',
                       timeout=300, cwd=str(PROJECT_ROOT))
    return r.returncode, (r.stdout + r.stderr)


def test_compiled_header_layout_matches_binary():
    if not HAVE_CL:
        raise unittest.SkipTest('本机无 MSVC6/wine，跳过编译器测试')
    rc, out = _compile_probe(_PROBE)
    assert rc == 0, '编译失败（gbFogParam/gbGfxManager 布局仍漂移）:\n' + out[-2000:]


if __name__ == '__main__':
    ok = fail = skip = 0
    for nm, fn in sorted(list(globals().items())):
        if nm.startswith('test_') and callable(fn):
            try:
                fn(); print('  PASS %s' % nm); ok += 1
            except unittest.SkipTest as e:
                print('  SKIP %s: %s' % (nm, e)); skip += 1
            except Exception as e:
                print('  FAIL %s: %s: %s' % (nm, type(e).__name__, e)); fail += 1
    print('Results: %d passed, %d failed, %d skipped' % (ok, fail, skip))
    sys.exit(1 if fail else 0)
