# 同 VA 多 mangled 名：别名发射器设计与证据（#714）

- 写于 2026-12-13 15:2x；只读调查，**未实现、未跑 codegen**（lead seq1 暂停等 #716）。
- 2026-12-13 15:4x 引入 #716 裁决定论（`docs/audit/2026-12-13-virtual-alias-verdict.md`）。

## 0. 结论（#716 定谳）

`#716` 判定这 5 个未解析虚名全部是**继承未建模**（派生 vtable 槽=基类体、槽 name=null、派生 methods 无条目），**真 ICF 为 0**；#714 必要范围为 **0**。正确修法在生成端 `emit_headers.py:36-78` 的槽名回填按 `bases` 继承，不是按「同 VA 已有名字」补名，更不是别名发射。

## 1. 数据：卡面 5 组与未解析符号

| VA | canonical body（decomp） | 注解类（方法） | 未解析的「同类」符号数 |
|---|---|---|---|
| `0x0051ca50` | `CCBParabolaWindow_ShowClippedint_0051ca50.json` | CCBParabolaWindow::ShowClipped(override) | `?ShowClipped@X@@UAEXH@Z` 52 个类 |
| `0x0051c880` | `CCBParabolaWindow_HideAllvoid_0051c880.json` | CCBParabolaWindow::HideAll(override) | `?HideAll@X@@UAEXXZ` 32 个类 |
| `0x00523100` | `CUtil_Createvoid_00523100.json` | CUtil::Create | `?Create@X@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` 52 个类 |
| `0x004c2850` | `CEffSParticle_ForwardToCalleevoid_004c2850.json` | CEffSParticle::ForwardToCallee | `?ForwardToCallee@X@@UAEHXZ` 11 个类 |
| `0x004bc7f0` | `ParticleEffect_UpdateParticlesfloat_int_int_int_004bc7f0.json` | ParticleEffect::UpdateParticles | `?UpdateParticles@X@@UAEXXZ` 11 个类 |

结论：这 5 组不是「同 VA 两家各有一个真名」的 ICF 对，而是**一整族派生类没有覆写、继承下来的虚函数**——原二进制里这些类表的槽指基类实现，本不该存在 `X::ShowClipped` 这样按派生类限定的符号。卡面「同 VA 多 mangled 名」只是这个族的表象。

## 2. MSVC6 下的两条可行路径（若确认要做别名）

| 路径 | 做法 | 适用条件 | 副作用 |
|---|---|---|---|
| **A. 同体多 COMDAT** | 为每个别名名生成一个同体函数（`/Gy` COMDAT），靠 `/OPT:ICF` 折叠回同 VA | 别名是**真实存在的独立函数**（真 ICF，或编译器为每个派生生成的同体覆写） | 生成量随类数膨胀（52/32/11/11）；`/OPT:ICF` 未开或折叠失败时字节/链接都变；不能只靠「同 VA」就发 |
| **B. `/alternatename`** | `#pragma comment(linker, "/alternatename:?alias@@...=?canonical@@...")` 让链接器把未定义别名指向 canonical | canonical 已有定义、别名只被引用不被定义；**语义确实等价**（真 ICF 或继承同体） | 是链接层假名：源码里不存在该函数，违反「annotation 是唯一来源」；会把「继承未建模」永久掩盖 |

两条路都能过链接门禁，但**A 只对真 ICF 成立，B 对继承族是掩盖**——本卡 5 组的形态是继承族，因此：

## 3. 建议（交 #716 裁决）

- **不建议实现别名发射**。正确修法是让 vtable 槽/调用点使用**基类 owner 的符号**（或补 `bases` 让派生类识别继承、不再要求派生限定名），属 #716/拆骨的归属面。
- 若 #716 明确其中某组是**真 ICF**（原二进制里确有独立同体函数被折叠），我只对那一组走路径 A，名单从数据读（`decomp` 有体 + 原 vtable 槽地址 = VA），默认关、两态读数。
- 本卡 `writeScopes` 含 `pipeline/gen/`，但**在裁决前不写生成器**；本 doc 即交付物（设计段 + 数据 + 否决理由）。

## 4. 复跑命令

```bash
python3 - <<'PY'
import json
u=json.load(open('data/status/link_census.json'))['unresolved']
for p in ('ShowClipped','HideAll','ForwardToCallee','UpdateParticles','Create'):
    print(p, sum(1 for k in u if p in k))
PY
```
