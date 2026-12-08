#!/usr/bin/env python3
"""#558 复编四单元（MSVC6 /O2），生成 /tmp/asm558/*.cod 供 diff4.py 使用。"""
import os
import subprocess
import sys

REPO = '/home/peng/workspace/PAL3Decomp'
VC6 = REPO + '/tools/compilers/msvc6.0'
OUT = '/tmp/asm558'


def w(p):
    return 'Z:' + os.path.abspath(p).replace('/', '\\')


def comp(src, obj):
    args = [
        'wine', w(VC6 + '/Bin/CL.EXE'), '/nologo', '/c',
        '/O2', '/Ob2', '/Oi', '/Ot', '/Oy', '/GF', '/Gy', '/GX', '/GR',
        '/MT', '/Gd', '/W3', '/DNDEBUG', '/DWIN32', '/D_WINDOWS', '/D_MBCS',
        f'/Fo{w(obj)}', '/FAcs', f'/Fa{w(os.path.dirname(obj))}/', w(src),
    ]
    for d in [REPO + '/include', REPO + '/pal3/src', VC6 + '/Include',
              REPO + '/tools/vc6/Include']:
        args.append('/I' + w(d))
    r = subprocess.run(args, capture_output=True, text=True, errors='replace',
                       env={**os.environ, 'WINEDEBUG': '-all'})
    print(src, 'RC=', r.returncode)
    if r.returncode:
        print(r.stdout[-1000:], r.stderr[-500:])
    return r.returncode


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    units = {
        'CCBSkillWindow': 'pal3/src/Combat/CCBSkillWindow.cpp',
        'CCBStageEffect': 'pal3/src/Combat/CCBStageEffect.cpp',
        'CEffCylinder': 'pal3/src/Effect/CEffCylinder.cpp',
        'CEffShock': 'pal3/src/Effect/CEffShock.cpp',
    }
    rc = 0
    for name, src in units.items():
        rc |= comp(os.path.join(REPO, src), os.path.join(OUT, name + '.obj'))
    sys.exit(rc)
