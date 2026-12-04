"""#422 防回退：7 个已建模的 PalScript 成员不得重新出现在 OVERLAP-VIEW WARN 里。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDED = [
    'g_bParticleSlhtInitFlag', 'g_bPartyFormationFlag', 'g_nPrevActiveRoleIndex',
    'g_nActiveRoleIndex', 'g_fRoleMoveSpeedThreshold', 'g_pathFinder', 'g_fTileWidth',
]


def test_landed_palscript_members_not_warned():
    r = subprocess.run([sys.executable, 'pipeline/check_annotations.py'], cwd=ROOT,
                       capture_output=True, text=True, timeout=600)
    out = r.stdout + r.stderr
    warns = [n for n in LANDED if ('OVERLAP-VIEW: %s ' % n) in out]
    assert warns == [], warns
