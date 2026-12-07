# 链接层 missing-def 三桶划分与 Top20 应落点

- 任务：#540（只读）。写域：本 doc 与 `data/status/link_missing_def.json`；未改注解、未跑 apply/export/codegen/probe/match。
- 数据源：`data/status/link_census.json`，`generated_at` = **2026-12-07T15:24:48**；`data/status/link_missing_def_buckets.json`（frozen 2026-12-07T11:16:03）提供逐符号 `kind/bucket/decl_text`。
- 口径：当前 unresolved 与 frozen 缺失定义行按 symbol JOIN，取 `kind=method` 且 `bucket=no_definition`；`decl_text` 含 `virtual` 且槽地址=0x55434f → B，其余 virtual → A，非 virtual → C。

## 0. 人口对账

| 项 | 值 |
|---|---|
| 卡面口径 | 308（doc `2026-12-06-link-unresolved-buckets.md:24` 的旧 census 快照） |
| 本次复现 | **299** |
| 差 | −9：上一轮 link_probe 后已消失的符号，见下 |
| 当前 unresolved unique | 917 |
| frozen missing rows | 978（no_definition 498 / def_in_fail_unit 476 / ctor_unresolved 4） |

差 9 的来源：frozen 978 里有、当前 917 里没有的符号；反向新增 91 个符号中 78 个是类方法且 `pal3/src` 都能 grep 到 `Class::Method(` 定义文本，故不进入 missing-def。两者合起来解释了 308→299 的漂移。

## 1. 三桶

| 桶 | 条数 | 判据 | 代表符号 |
|---|---|---|---|
| A 派生头重声明继承槽 | 284 | `decl_text` 含 virtual、有槽地址且≠0x55434f | `UIFrameWnd::Create`(7)、`CEffObj::UpdateFrame`(5)、`PalScriptWaitObj::GetType`(5) |
| B 纯虚/purecall 槽 | 6 | virtual、槽地址=0x0055434f | `PAL3VisNode::slot_1`(5)、`CEffObj::AllocEffect`(5) |
| C 生成器漏定义 | 9 | 非 virtual 或 virtual 无槽地址 | `UIFrameWnd::BBB0`(4) |
| **合计** | **299** | A+B+C=299 | 与 JSON `rows` 长度一致 |

复现命令：

```bash
python3 - <<'PY'
import json,re,collections
c=json.load(open('data/status/link_census.json'))['unresolved']
old={r['symbol']:r for r in json.load(open('data/status/link_missing_def_buckets.json'))['rows']}
xs=[]
for s,w in c.items():
    r=old.get(s)
    if not(r and r['kind']=='method' and r['bucket']=='no_definition'): continue
    m=re.search(r'0x([0-9a-fA-F]+)',r['decl_text'] or ''); a=(m.group(1).lower().lstrip('0') if m else '')
    b='B_pure_virtual' if 'virtual' in (r['decl_text'] or '') and a=='55434f' else ('A_inherited_slot_redecl' if 'virtual' in r['decl_text'] else 'C_generator_missing')
    xs.append((s,len(w),b))
print(len(xs),collections.Counter(x[2] for x in xs))
PY
```

## 2. 前 20 符号应落点

| # | mangled | 类 | 成员 | 应落注解/发射点 |
|---|---|---|---|---|
| 1 | `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIFrameWnd | Create | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445b90） |
| 2 | `?AllocEffect@CEffObj@@UAEPAXXZ` | CEffObj | AllocEffect | 纯虚/purecall 槽 0x55434f；不生成定义，vtable 保持 purecall |
| 3 | `?DestroyEffect@CEffObj@@UAEXXZ` | CEffObj | DestroyEffect | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x401800） |
| 4 | `?GetType@PalScriptWaitObj@@UAEXXZ` | PalScriptWaitObj | GetType | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x44ab00） |
| 5 | `?UpdateFrame@CEffObj@@UAEXM@Z` | CEffObj | UpdateFrame | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x4af760） |
| 6 | `?UpdateFrame@PalScriptWaitObj@@UAEXXZ` | PalScriptWaitObj | UpdateFrame | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x4af760） |
| 7 | `?slot_1@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_1 | 纯虚/purecall 槽 0x55434f；不生成定义，vtable 保持 purecall |
| 8 | `?BBB0@UIFrameWnd@@QAEXXZ` | UIFrameWnd | BBB0 | 生成器漏定义；在类 JSON/functions.json 补该地址 method 条目发射定义 |
| 9 | `?Create@UIListBox@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIListBox | Create | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445b90） |
| 10 | `?HideAll@UIListBox@@UAEXXZ` | UIListBox | HideAll | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x43de40） |
| 11 | `?Create@UIProgressBar@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UIProgressBar | Create | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445b90） |
| 12 | `?Create@UITextArea@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z` | UITextArea | Create | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445b90） |
| 13 | `?OnMessage@UIProgressBar@@UAEHHIH@Z` | UIProgressBar | OnMessage | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445d10） |
| 14 | `?OnMessage@UITextArea@@UAEHHIH@Z` | UITextArea | OnMessage | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445d10） |
| 15 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | UIFrameWnd | ShowClipped | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445e70） |
| 16 | `?ShowClipped@UIProgressBar@@UAEXH@Z` | UIProgressBar | ShowClipped | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x445e70） |
| 17 | `?slot_2@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_2 | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x542102） |
| 18 | `?slot_5@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_5 | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x54211a） |
| 19 | `?slot_6@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_6 | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x542114） |
| 20 | `?slot_7@PAL3VisNode@@UAEXXZ` | PAL3VisNode | slot_7 | 派生头重声明继承槽；应删/标记 declaration_only，调用回退基类符号（slot 0x54210e） |

## 3. 两条只读推演

### 3.1 UIFrameWnd::Create（A 桶，7 站点）

- 现状：`pal3/src/Misc/UIFrameWnd.h:23` 写 `virtual int Create(int, tagRECT *, UIWnd *); // slot4 0x00445b90`，但派生类没有自己的函数体；链接要的是 `?Create@UIFrameWnd@@UAEHHPAUtagRECT@@PAVUIWnd@@@Z`。
- 只读推演：删除/注释该行后，调用方解析到基类 `UIWnd::Create`（同槽 0x00445b90，已有定义），该 mangled 符号不再被引用 ⇒ 这条 unresolved 消失。不改本卡写域。
- 或者保留声明但标 `declaration_only`/`inherited_slot`，让生成器不发射派生定义。

### 3.2 UIFrameWnd::BBB0（C 桶，4 站点）

- 现状：`pal3/src/Misc/UIFrameWnd.h:28` 有 `void BBB0(); // 0x0043bbb0`，二进制 0x0043bbb0 是函数体；注解 `UIFrameWnd` 没有该地址 method 条目，生成器因此不发射定义。
- 只读推演：在 `data/annotations/structs/UIFrameWnd.json`（本卡不改）补 `methods["0x0043bbb0"]`，给定 class/thiscall/sig；codegen 会按该条目发射 `UIFrameWnd::BBB0` 定义 ⇒ 链接符号出现。名称是现状占位名，落地卡需同时正名。

## 4. 边界与未覆盖

- 299 与卡面 308 的差已在 §0 逐因说明；若 QA 要求严格 308 行，需用 11:16 的 frozen census 重放，但那不是当前 `link_census.json`。
- A 桶的 284 条不是 284 个独立源文件修改点：同一继承槽在多个派生头重复声明，落地卡应按 `(基类,槽)` 聚合。
- B 桶 6 条是纯虚槽，不应“补定义”来消警；正确处置是 vtable 保留 purecall。
- 本卡只读；JSON 与 doc 同源生成，复跑命令见 §1。

## 5. 复跑/自检

```bash
python3 -m json.tool data/status/link_missing_def.json >/dev/null
python3 - <<'PY'
import json; d=json.load(open('data/status/link_missing_def.json')); print(len(d['rows']), d['counts'])
PY
git status --porcelain | grep -E 'link-missing-def|link_missing_def'
```

## 6. 只读边界与 git status 现场

本卡**只新建**两个写域文件：

```
?? data/status/link_missing_def.json
?? docs/audit/2026-12-07-link-missing-def-buckets.md
```

`git status --porcelain` 另含 12 条认领前/并发的工作树改动（`data/annotations/functions.json` mtime 18:10、`globals.json` 17:54、`pipeline/compare_pal3.py` 12-06 11:23、`stage5_fixup.py` 18:40 等，均非本卡写域）；本卡没有对它们执行写操作，也没有跑 `apply/export/codegen/probe/match`。

## 7. 数据源时间

- `link_census.json` `generated_at` = 2026-12-07T15:24:48。
- `link_missing_def_buckets.json` frozen `generated_at` = 2026-12-07T11:16:03。
- 所以卡面 308 与本次 299 的差是**两次 snapshot 之间**的符号漂移，不是分类条件变化。
