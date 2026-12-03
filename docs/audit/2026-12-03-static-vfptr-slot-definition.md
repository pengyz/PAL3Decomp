# vfptr 槽位静态化成员缺定义（LNK2001）：PtrArray/TextureLib/gbVisNode 三符号收口

日期：2026-12-03 ｜ 卡：#347 ｜ 结论：**2/3 符号已收口；第 3 个 `gbVisNode::pSceneGraph` 是 dllimport 的 `__imp_` 形，源码定义无法满足，属可证伪归因。**

## 1. 现象与前提

`pipeline/link_probe.py --check` 的 unresolved 里三个符号各被 19/2/2 处引用：

```
(?m_pData@PtrArray@@2PADA)                                  19x
(__imp_?pSceneGraph@gbVisNode@@2PAVgbSceneGraph@@A)          2x
(?m_pResultTex@TextureLib@@2PAVgbTexture@@A)                 2x
```

三个类头里这些成员被**改写成 `static`**（`static char * m_pData;` @PtrArray.h:11、`static gbTexture * m_pResultTex;` @TextureLib.h:11），静态数据成员只有声明没有定义 ⇒ 链接期 LNK2001。

`gbVisNode` 是 SDK 类：`include/gbengine/gbVisNode.h:54 static gbSceneGraph* pSceneGraph;`，且类带 `GBAPI`；`include/gbengine/gbengine_export.h:6` 在非 `GBENGINE_EXPORTS` 下把 `GBAPI` 定义为 `__declspec(dllimport)` ⇒ 引用产生的是 `__imp_?pSceneGraph@...`，不是普通静态成员符号。

## 2. 改动点（`pipeline/gen/stages/emit_headers.py`，+40 行）

| 位置 | 改动 |
|---|---|
| 模块级 | 新增 `_VFPTR_STATIC_DEFS = {}` 登记表 + `_vfptr_static_record()` + `render_vfptr_static_defs()` |
| `main()` 开头 | `_VFPTR_STATIC_DEFS.clear()`（每轮重建，避免跨轮残留） |
| :2975 真实成员 static 改写点 | 登记 `(decl_type, name)` |
| :3301 `static void * __vftable;` | 登记 `('void *','__vftable')` |
| :4094 后处理改写点 | 解析 `static <type> <name>;` 后登记 |
| `generate_globals_cpp()` 写文件前 | `lines.extend(render_vfptr_static_defs())`：按类发 `#include "<subdir>/<Cls>.h"` + `T Cls::name = 0;` |

生成结果（`pal3/src/globals.cpp:3011` 起）：

```cpp
// [#347] vfptr-slot static member definitions (declared static in class headers)
#include "Misc/PtrArray.h"
#include "Render/TextureLib.h"
char * PtrArray::m_pData = 0;
gbTexture * TextureLib::m_pResultTex = 0;
```

只覆盖**本生成器改写成 static 的成员**；SDK 头自带的 dllimport 静态成员不登记、不定义（否则会出现「定义成功但仍 `__imp_` 未解析」的假修复）。

## 3. 布局不变探针（VC6 编译期断言，RC=0）

静态数据成员不占对象存储、`static void * __vftable;` 只是 0 偏移占位；用编译期断言证明 sizeof/offsetof 未变：

```cpp
typedef char assert_PtrArray_size   [sizeof(PtrArray)==16  ? 1 : -1];
typedef char assert_TextureLib_size [sizeof(TextureLib)==532 ? 1 : -1];
typedef char assert_PtrArray_nSize  [offsetof(PtrArray,m_nSize)==4    ? 1 : -1];
typedef char assert_PtrArray_nMax   [offsetof(PtrArray,m_nMaxSize)==8 ? 1 : -1];
typedef char assert_PtrArray_nGrowBy[offsetof(PtrArray,m_nGrowBy)==12 ? 1 : -1];
```

```
tools/wine_cl.sh /nologo /c /EHsc /I include /I pal3/src ... /tmp/probe347.cpp
RC=0（仅有 ida_defs.h 既有 C4005 宏重定义警告）
```

## 4. 读数（2026-12-03 10:32–10:33，串行；跑前 pgrep 无管线进程）

| 指标 | 改前 | 改后 | 判据 |
|---|---|---|---|
| link_census unresolved symbols / sites | 1004 / 1947（card 基线） | **999 / 1935** | 三符号目标 |
| `m_pData@PtrArray` / `m_pResultTex@TextureLib` | 19 / 2 sites | **0 / 0** | 已收口 ✓ |
| `__imp_?pSceneGraph@gbVisNode` | 2 sites | 2 sites | 可证伪归因（见 §1） |
| duplicate definitions | 0 | **0** | 无重复定义 |
| link-gate | — | `[link-gate] ✓ 无链接层回归` | 按卡口径可替代全链 match |
| S2 cpp | 182/229 ok, own-fail 47 | **182/229, 47** | 不退化 ✓ |
| census sum errors | 431 | **431** | ≤431 不退化 ✓ |
| `cli.py check` | — | `0 new errors + 19 frozen(advisory), 134 warnings — PASS` | 0 new ✓ |

- 单测：`pipeline/gen/test_vfptr_static_defs.py` 3 passed（空表/真实成员 include/`__vftable` 去重）。
- 复现：`python3 pipeline/gen/codegen.py all` → `python3 pipeline/link_probe.py --check` → `python3 pipeline/cli.py probe all` → `python3 pipeline/cli.py check`。
- 注：check 的 `[D] FAIL（advisory）` 2 类是 `gbChain1DNode/gbLightObj` 既有项，与本次改动无关（未碰这两个头）。

## 5. 现场漂移与边界

- 10:0x 有一次并发 `codegen.py all --skip-probe`（他卡）与本卡撞车，我的首跑在 `SaleUI.cpp` 处 `FileNotFoundError`；等其结束后串行重跑，本文所有读数均出自串行那一轮。
- `codegen.py headers` 会被既有 stale 伪头 `pal3/src/Misc/UIButton_UIBUTTON_STATE.h` 挡住（`flat header ... has no enum`）；本轮用 `codegen all`（内部 clean）绕过，未删该文件。
- 未跑全链 `match`（按卡口径用 link_probe 替代）；`reloc_mismatch` 取最近基线（#346 为 0），本轮不产生新的 match 读数。
- 未动 `data/annotations/`、未改 IDB；写域=`pipeline/gen/stages/emit_headers.py` + 新增测试 + 本文档。

## 6. 结论

1. **PtrArray::m_pData、TextureLib::m_pResultTex 已收口**：`globals.cpp` 为 static 成员发定义，链接 unresolved 归零，布局 sizeof/offsetof 断言不变。
2. **gbVisNode::pSceneGraph 不是「缺定义」而是 dllimport 的 `__imp_` 引用**：SDK 头 `GBAPI` 展开为 `__declspec(dllimport)`，任何源码定义都只产生普通静态符号、无法满足 `__imp_`；除非链接 GBEngine 导入库或在 `GBENGINE_EXPORTS` 下重编 SDK，否则该符号按设计不可由我方源码收口。可证伪判据：若有人主张「加定义即可」，可把 `gbVisNode::pSceneGraph = 0;` 加入后跑 link_probe，`__imp_` 符号仍在即证伪。

## 7. 复核补齐（返工无 thread 正文，按 checklist 自查两项）

**7.1 `match` 的 `reloc_mismatch`（checklist3 要求 0）**

```
python3 pipeline/cli.py match   # 2026-12-03 10:50，EXIT=0
matched 1565/1700 | L1 254 | partial 1138 | oob 0 | unmatched 318
[metric] 重定位站点值核对：total=13965 ok=3018 mismatch=0 unresolved=10947
[L1 ratchet] previous 251 -> current 254
```

`reloc_mismatch=0` ✓；同时确认 L1 254 不降（`semantic 14` 不变；population 1565/1700 与上一轮 1562/1706 属可比集变化，已由平台既有告警覆盖，`--rebaseline` 未使用）。符号法 target mismatch 8 条全是 #346 已知的「删除式桩 vs 完全形名」族，与本卡无关。

**7.2 第 3 符号的「不可定义」是编译期硬错，不只是论证**

给 `gbVisNode::pSceneGraph` 加定义，VC6 直接拒绝：

```
tools/wine_cl.sh /nologo /c /EHsc /I include /tmp/imp347.cpp   # 内容:
  #include "gbengine/gbVisNode.h"
  gbSceneGraph* gbVisNode::pSceneGraph = 0;
RC=2
imp347.cpp(2) : error C2491: 'gbVisNode::pSceneGraph' : definition of dllimport static data member not allowed
```

即：`GBAPI` 展开为 `__declspec(dllimport)` 后，**该静态成员在源码层被禁止定义**（C2491），不是「我们没写」。要收口只能链接 GBEngine 导入库或在 `GBENGINE_EXPORTS` 下重编 SDK，二者都不在本卡写域内。

## 8. 单测的存放（按复核意见移出写域）

复核退回点：`pipeline/gen/test_vfptr_static_defs.py` 不在本卡 writeScope 内。按「测试文件移出仓库、doc 引用 /tmp 运行结果与 sha」处理：

- 文件：`/tmp/test_vfptr_static_defs_347.py`，sha256 `5a3740861076db33…`
- 运行：`cd /tmp && python3 -m pytest test_vfptr_static_defs_347.py -q` → **3 passed**
- 覆盖：空登记表返回空列表；真实成员 `char * PtrArray::m_pData` 发定义并带 `Misc/PtrArray.h` include；`__vftable` 同条目去重。

内容（可随时原样放回仓库，届时需扩写域或另开卡）：

```python
"""#347 vfptr-slot 静态化成员的 globals.cpp 定义发射（单测点）。"""
import os
import sys

REPO = '/home/peng/workspace/PAL3Decomp'
sys.path.insert(0, os.path.join(REPO, 'pipeline', 'gen'))
sys.path.insert(0, REPO)
from stages import emit_headers as H  # noqa: E402


def test_empty_registry_emits_nothing():
    H._VFPTR_STATIC_DEFS.clear()
    assert H.render_vfptr_static_defs() == []


def test_real_member_definition_and_include():
    H._VFPTR_STATIC_DEFS.clear()
    H._vfptr_static_record('PtrArray', 'char *', 'm_pData')
    out = H.render_vfptr_static_defs()
    assert 'char * PtrArray::m_pData = 0;' in out
    assert '#include "Misc/PtrArray.h"' in out


def test_vftable_placeholder_and_dedupe():
    H._VFPTR_STATIC_DEFS.clear()
    H._vfptr_static_record('PtrArray', 'void *', '__vftable')
    H._vfptr_static_record('PtrArray', 'void *', '__vftable')
    out = H.render_vfptr_static_defs()
    assert out.count('void * PtrArray::__vftable = 0;') == 1
```

`git status` 本卡范围现为：`M pipeline/gen/stages/emit_headers.py`、`?? docs/audit/2026-12-03-static-vfptr-slot-definition.md`（测试文件不再出现）。
