"""R4 边界二回归（#45 2026-11-27）：四个 fade 各减 4B 与 ScreenEffectMgr 168→152。

病灶（实测，勿改写）：`PalScriptWaitObj` 被注解建模成非多态 POD
（`0x0 m_nTodo_000 void*` 当数据成员、无 vtables），而派生类 `ScreenEffect` 声明了虚析构
⇒ MSVC 在 offset 0 插 vfptr、基类子对象整体后移 4 ⇒ ScreenEffect 28、四 fade 28/32/28/28、
ScreenEffectMgr 168（4 个 fade 子对象各 +4）。

真值来源：#34 证据 `docs/specs/2026-11-27-screenfade-size-4b-evidence.md`、
施工图 `docs/specs/2026-11-27-r4-screenfade-landing-plan.md` §1/§2/§4：
* ScreenEffect 24（ctor 0x4BDF10 最大写 [eax+0x14]，终点 0x18）
* ScreenFadeIn 28（ctor 0x4BE8D0 写 [esi+0x18]=1，`m_first@0x18`）
* ScreenFadeOut/White/White2 24（ctor 0x4BEA60 / 0x4BEBB0 / 0x4BED00 最大写 [esi+0x14]/[esi+0x0C]）
* ScreenEffectMgr 152（ctor 0x4BDFB0 最大写 [esi+0x94]；实例 0xDE7DF8 与 guard 0xDE7E90 间距 0x98）
* 不回退：UICaption 96、Role 8704

两层：
* A. 注解层（秒级）：五类 binary_size 已是 28/24/24/24/152；
  `PalScriptWaitObj` 必须是多态模型（vtables 含 0x0056AFA4 三槽、0x0 不再是数据成员）。
* B. 编译器裁判（需 MSVC6/wine）：真实生成头上 sizeof/offsetof 静态断言编译通过。
  修复前必然报 C2118（实测 ScreenEffect 28 / FadeIn 32 / Mgr 168 / m_nType 12 / m_first 28）。

运行：``python3 tests/test_r4_screenfade_sizes.py``（pytest 在 collect 阶段崩，见仓内约定）
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / 'pipeline'))

CL = PROJECT_ROOT / 'tools' / 'compilers' / 'msvc6.0' / 'Bin' / 'CL.EXE'
HAVE_CL = os.path.exists(str(CL))

PSWO_VTABLE = '0x0056afa4'
MGR_VTABLE = '0x0056f508'


def _ann(cls):
    return json.loads((PROJECT_ROOT / 'data' / 'annotations' / 'structs' / ('%s.json' % cls))
                      .read_text(encoding='utf-8'))


# ===================== A. 注解层 =====================

def test_target_sizes_declared():
    """五类 binary_size 必须与二进制真值一致（施工图 §1.1）。"""
    expect = {'ScreenEffect': 24, 'ScreenFadeIn': 28, 'ScreenFadeOut': 24,
              'ScreenFadeWhite': 24, 'ScreenFadeWhite2': 24, 'ScreenEffectMgr': 152}
    for cls, size in expect.items():
        got = _ann(cls).get('binary_size')
        assert got == size, '%s binary_size=%r 期望 %d' % (cls, got, size)


def test_fade_base_size_points_at_screen_effect():
    """四类 fade 的 base_size 必须等于 ScreenEffect 的真尺寸 24（布局由基类决定）。"""
    for cls in ('ScreenFadeIn', 'ScreenFadeOut', 'ScreenFadeWhite', 'ScreenFadeWhite2'):
        d = _ann(cls)
        assert d.get('base_size') == 24, (cls, d.get('base_size'))
        assert [b['name'] for b in d.get('bases') or []] == ['ScreenEffect'], (cls, d.get('bases'))


def test_pal_script_wait_obj_is_polymorphic():
    """PSWO 必须建模为多态：0x0 是 vfptr（0x0056AFA4），不能当数据成员。"""
    d = _ann('PalScriptWaitObj')
    assert d.get('binary_size') == 8, d.get('binary_size')
    vt = [str(v.get('addr', '')).lower() for v in (d.get('vtables') or [])]
    assert PSWO_VTABLE in vt, 'PalScriptWaitObj 缺 vtables %s（现状 %r）' % (PSWO_VTABLE, vt)
    assert '0x0' not in (d.get('known_members') or {}), \
        'PalScriptWaitObj 的 0x0 仍是数据成员（应为 vfptr）: %r' % (d.get('known_members') or {})


def test_uicaption_has_single_base_vtable():
    """UICaption 不应重复声明 PSWO 的次基表（同一地址只保留一份，施工图 §2.2）。"""
    d = _ann('UICaption')
    addrs = [str(v.get('addr', '')).lower() for v in (d.get('vtables') or [])]
    assert addrs.count(PSWO_VTABLE) == 0, 'UICaption 仍重复声明 %s: %r' % (PSWO_VTABLE, addrs)


# ===================== B. 编译器裁判 =====================

_PROBE = r'''
#include <stddef.h>
#include "Misc/PalScriptWaitObj.h"
#include "Effect/ScreenEffect.h"
#include "Misc/ScreenFadeIn.h"
#include "Misc/ScreenFadeOut.h"
#include "Misc/ScreenFadeWhite.h"
#include "Misc/ScreenFadeWhite2.h"
#include "Effect/ScreenEffectMgr.h"
#include "Misc/UICaption.h"
#include "Role/Role.h"

typedef char chk_pswo[(sizeof(PalScriptWaitObj) == 8) ? 1 : -1];
typedef char chk_effect[(sizeof(ScreenEffect) == 24) ? 1 : -1];
typedef char chk_effect_type[(offsetof(ScreenEffect, m_nType) == 8) ? 1 : -1];
typedef char chk_effect_hold[(offsetof(ScreenEffect, m_hold) == 0x14) ? 1 : -1];
typedef char chk_fadein[(sizeof(ScreenFadeIn) == 28) ? 1 : -1];
typedef char chk_fadein_first[(offsetof(ScreenFadeIn, m_first) == 0x18) ? 1 : -1];
typedef char chk_fadeout[(sizeof(ScreenFadeOut) == 24) ? 1 : -1];
typedef char chk_fadewhite[(sizeof(ScreenFadeWhite) == 24) ? 1 : -1];
typedef char chk_fadewhite2[(sizeof(ScreenFadeWhite2) == 24) ? 1 : -1];
typedef char chk_mgr[(sizeof(ScreenEffectMgr) == 152) ? 1 : -1];
typedef char chk_mgr_fadein[(offsetof(ScreenEffectMgr, m_fadeIn) == 0x4) ? 1 : -1];
typedef char chk_mgr_fadeout[(offsetof(ScreenEffectMgr, m_fadeOut) == 0x20) ? 1 : -1];
typedef char chk_mgr_white[(offsetof(ScreenEffectMgr, m_fadeWhite) == 0x38) ? 1 : -1];
typedef char chk_mgr_white2[(offsetof(ScreenEffectMgr, m_fadeWhite2) == 0x50) ? 1 : -1];
typedef char chk_mgr_queue[(offsetof(ScreenEffectMgr, m_activeQueue) == 0x68) ? 1 : -1];
typedef char chk_mgr_effect[(offsetof(ScreenEffectMgr, m_pEffect) == 0x8C) ? 1 : -1];
typedef char chk_mgr_count[(offsetof(ScreenEffectMgr, m_nEffectCount) == 0x94) ? 1 : -1];
typedef char chk_no_regress_caption[(sizeof(UICaption) == 96) ? 1 : -1];
typedef char chk_no_regress_role[(sizeof(Role) == 8704) ? 1 : -1];
'''


def _compile_probe(src):
    d = tempfile.mkdtemp(prefix='fade45_')
    cpp = os.path.join(d, 'probe.cpp')
    Path(cpp).write_text(src, encoding='utf-8')
    includes = ['/I' + str(PROJECT_ROOT / 'include'),
                '/I' + str(PROJECT_ROOT / 'pal3' / 'src'),
                '/I' + str(PROJECT_ROOT / 'tools' / 'compilers' / 'msvc6.0' / 'Include'),
                '/I' + str(PROJECT_ROOT / 'tools' / 'vc6' / 'Include')]
    cmd = ['wine', 'Z:' + str(CL).replace('/', '\\'), '/nologo', '/TP', '/c',
           '/W3', '/O2', '/MT'] + includes + \
          ['/Fo' + 'Z:' + os.path.join(d, 'probe.obj').replace('/', '\\'),
           'Z:' + cpp.replace('/', '\\')]
    r = subprocess.run(cmd, capture_output=True, text=True, errors='replace',
                       timeout=300, cwd=str(PROJECT_ROOT))
    return r.returncode, (r.stdout + r.stderr)


def test_generated_header_sizes_match_binary():
    """生成头的 sizeof/offsetof 必须回到二进制真值（编译器静态断言）。"""
    if not HAVE_CL:
        raise unittest.SkipTest('本机无 MSVC6/wine，跳过编译器测试')
    rc, out = _compile_probe(_PROBE)
    assert rc == 0, '编译失败（布局仍漂移）:\n' + out[-2000:]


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
