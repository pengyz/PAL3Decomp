# #716 未解析虚名归属裁决：真 ICF / 继承未建模 / 归属错

范围：5 个未解析虚名（UIFrameWnd/UIScene 的 ShowClipped、HideAll，UIButton/UIProgressBar 的 ShowClipped）。只读，写域仅本 doc；不跑管线、不改注解。

## 0 结论

| # | 未解析名 | 判定 | ctor 写表 | 体首字节 |
|---:|---|---|---|---|
| 1 | `?ShowClipped@UIFrameWnd@@UAEXH@Z` | **继承未建模** | `43BB78: c7 06 b8 ac 56 00`（[esi]=0x56ACB8） | `445E70: 8b 41 34`（mov eax,[ecx+0x34]） |
| 2 | `?HideAll@UIFrameWnd@@UAEXXZ` | **继承未建模** | `43BB78: c7 06 b8 ac 56 00` | `445C10: 56 8b f1 57`（push esi; mov esi,ecx; push edi） |
| 3 | `?HideAll@UIScene@@UAEXXZ` | **继承未建模** | `43BB78: c7 06 b8 ac 56 00` | `445C10: 56 8b f1 57` |
| 4 | `?ShowClipped@UIButton@@UAEXH@Z` | **继承未建模** | `43F871/F98D: c7 06 64 ad 56 00`（[esi]=0x56AD64） | `445E70: 8b 41 34`（基类体；UIButton 自己的 `43F9C0: 56 8b f1 57` 是 HideAll） |
| 5 | `?ShowClipped@UIProgressBar@@UAEXH@Z` | **继承未建模** | `43909D/914D: c7 06 20 ac 56 00`（[esi]=0x56AC20） | `445E70: 8b 41 34`（基类体；自己的 `439810: 56 8b f1 57` 是 HideAll） |

**总判：#714 的别名发射器对这 5 条不必要；必要范围为 0。** 这 5 条不是“同一份体、多个 mangled 名”的真 ICF，而是派生类 vtable 槽沿用了基类体、但槽名/方法条目没建模。正确修法是补派生 vtable 槽名/继承发射，不能靠给同一 VA 强发多个 mangled 别名来掩盖。

## 1 判据

- **真 ICF 折叠**：同一 VA 下确有多个**独立 mangled 名**，且每个名字都有被引用的证据；同名/同体是由链接器折叠产生。
- **继承未建模**：派生类 vtable 槽值等于基类实现 VA，派生类 `methods` 里没有该虚函数条目，槽 `name` 为 null；派生类的 mangled 名不应独立存在。
- **归属错**：体在另一个 VA/另一个类，注解把符号挂到了错误 owner。

本卡的 5 条都满足“继承未建模”的三条件：槽值=基类 VA、槽 name=null、派生 methods 无条目。

## 2 逐条证据

### 2.1 ShowClipped@UIFrameWnd

- vtable：`data/annotations/structs/UIFrameWnd.json` 的 `0x0056ACB8`，slot0=`0x00445E70`，`name=null`。
- methods：UIFrameWnd.methods 无 `0x00445E70`，无 `ShowClipped` 条目。
- 体：`0x00445E70` 是 `UIWnd::ShowClipped` 的体（identity size=37，ann_class=UIWnd）；派生类没有自己的独立体。
- PDB：无 `ShowClipped`/`UIFrameWnd::ShowClipped` 符号（PAL3A 缺），不能拿 PDB 反证“无体”。
- 判定：**继承未建模**，不是 ICF。

### 2.2 HideAll@UIFrameWnd

- vtable：同表 slot3=`0x00445C10`，`name=null`。
- methods：UIFrameWnd.methods 无 `0x00445C10`，无 `HideAll` 条目。
- 体：`0x00445C10` 是 `UIWnd::HideAll`（identity size=68，ann_class=UIWnd）；派生类无独立体。
- PDB：无同名符号。
- 判定：**继承未建模**。

### 2.3 HideAll@UIScene

- vtable：`structs/UIScene.json` 的 `0x0056ACB8`，slot3=`0x00445C10`，`name=null`。
- methods：UIScene.methods 无 `0x00445C10`，无 `HideAll` 条目。
- 体：同 `UIWnd::HideAll`（0x00445C10，size=68）；UIScene 没有独立体。
- PDB：无同名符号。
- 判定：**继承未建模**。

### 2.4 ShowClipped@UIButton

- vtable：`structs/UIButton.json` 的 `0x0056AD64`，slot0=`0x00445E70`，无 name。
- methods：UIButton.methods 只有 HideAll（`0x0043F9C0`），**没有** ShowClipped。
- 体：`0x0043F9C0` 是 UIButton 自己的 HideAll（size=57），与 ShowClipped 无关；ShowClipped 仍走基类 0x00445E70。
- PDB：无 `UIButton::ShowClipped` 符号。
- 判定：**继承未建模**；UIButton 覆盖 HideAll 不改变 ShowClipped 的继承事实。

### 2.5 ShowClipped@UIProgressBar

- vtable：`structs/UIProgressBar.json` 的 `0x0056AC20`，slot0=`0x00445E70`，无 name。
- methods：UIProgressBar.methods 只有 HideAll（`0x00439810`），没有 ShowClipped。
- 体：`0x00439810` 是自己的 HideAll（size=62）；ShowClipped 仍走基类 0x00445E70。
- PDB：无同名符号。
- 判定：**继承未建模**。

## 3 机制：为什么“按同 VA 已有名字补名”会制造未解析

派生 vtable 槽的地址是基类 VA，但槽 `name` 为 null；生成器如果只用“同 VA 已有名字”回填槽名，就会在派生类头里补出 `virtual void HideAll();`/`virtual void ShowClipped(int);`，而 `methods` 里没有派生条目、decomp 里也没有派生体。结果：

- 头文件有派生类虚声明；
- 源文件只发基类 `UIWnd::HideAll`/`UIWnd::ShowClipped`；
- 链接时出现 `?HideAll@UIFrameWnd@@UAEXXZ`/`?ShowClipped@UIScene@@UAEXH@Z` 未解析。

这正是 lead seq2 说的“派生类没覆盖、生成端仍按派生类声明/调用它”的形态；也是“别名发射器不必要”的直接反证：问题在继承建模，不在缺少同 VA 别名。

## 4 对 #714 的建议

- **不把这 5 条算进别名发射器范围**；必要范围=0。
- 生成端锚点：`pipeline/gen/stages/emit_headers.py:36-78` 的 `_slot_name_map()`/`_mapped_slot_row()`/`_mapped_slot_name()`（`by_cls` 先查、`by_addr` 同 VA 兜底），使用点 `:3750/:3754/:3778`（虚声明发射）；名字来源是 `data/status/vtable_slot_naming.json` 的 per-class A 级行（UIFrameWnd slot0=ShowClipped、slot3=HideAll 等 15 行）。应在派生 vtable 槽 `name=null` 时按 `bases` 链继承基类条目，而不是按“同 VA 已有名字”补名。`collect.py` 没有 slot_name/vtable_slot_naming 回填代码，不应再指向它。
- 若要验证，先只修 `UIFrameWnd`/`UIScene` 的槽0/槽3：预期这 3 个未解析名消失，且不新增 `UIFrameWnd::HideAll` 定义；UIButton/UIProgressBar 的 ShowClipped 同理。
- 全量 true ICF 仍需另扫；本 doc 只对 5 个抽样给出“不是 ICF”的定谳，不能外推为所有 121 条别名都不需要发射器。

## 5 复跑

```
python3 - <<'PY'
import json
for cls in ['UIWnd','UIFrameWnd','UIScene','UIButton','UIProgressBar']:
 d=json.load(open('data/annotations/structs/%s.json'%cls))
 for v in d.get('vtables') or []:
  print(cls,v['addr'],[(s.get('addr'),s.get('name')) for s in v['slots'][:4]])
 print(cls,'methods',[(k,v.get('name')) for k,v in d.get('methods',{}).items() if v.get('name') in ('HideAll','ShowClipped')])
PY
python3 - <<'PY'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
for va in ['0x00445e70','0x00445c10','0x0043f9c0','0x00439810']:
 print(va,[(r['size'],r.get('ann_class')) for r in rows if r['va'].lower()==va])
PY
```
