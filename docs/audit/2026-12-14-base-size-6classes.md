# 6 个 bases 被清空类的 base_size 定界（#752 后复核）
> 只读审计：2026-12-14；写域仅本 doc + JSON。**#752 后前提已变**：`_guard_base_class()` 会自动派生 base_size 并保留继承，`ida_structs.json`(17:41:55) 的 `scScriptInstance/UICamera` bases 已非空。
## §0 结论
| 类 | 结论 | 派生值/候选 | 人工加 base_size？ | 当前 IDB bases | 派生类首个成员现有偏移 | 加 base_size 后预期偏移 | 影响符号（≥2，详见 §2） |
|---|---|---|---|---|---|---|---|
| scScriptInstance | **已自动修复（#752 派生）** | 68 | **否** | `[UIWnd]` | N/A（无自有成员） | N/A | force2end、jmpto |
| UICamera | **已自动修复（#752 派生）** | 68 | **否** | `[UIWnd]` | **0x44**（17:48 codegen 后实测） | **0x44**（drift=0） | IsPointVisible、FindNearest、FindVisible、FindNearestTarget |
| GameObject | **证据不足**（候选56） | 56 | 否 | null（无条目） | N/A（当前生成头仅 `_tail_000[4]`） | 若补基类则 0x0（不落） | GameObject ctor、Object 方法 |
| CEffTime | **证据不足**（候选36） | 36 | 否 | null（无条目） | N/A（scalar wrapper4） | 不落 | Init、Render（PDB 参考） |
| CEffTemplate | **证据不足**（候选36） | 36 | 否 | null（无条目） | N/A（scalar wrapper4） | 不落 | Init、Render（PDB 参考） |
| CEffCamera | **证据不足**（候选36） | 36 | 否 | null（无条目） | N/A（scalar wrapper4） | 不落 | Init、Render（PDB 参考） |

统计：**自动派生/无需人工 2 条（scScriptInstance/UICamera）**；**证据不足 4 条（GameObject + CEffTime/CEffTemplate/CEffCamera）**；**需要人工加 base_size 0 条**。本卡不写任何 annotation。

## §1 为什么前提变了
`pipeline/ida/apply_annotations.py:527-537` 的 `_guard_base_class()`：`bases` 有值但缺 `base_size` 时，从基类注解的二进制尺寸派生并**保留继承**；`pipeline/gen/stages/emit_headers.py:3122-3139` 再从 IDB 的 `bases[]` + 基类 `size` 计算 `base_size = max(b.offset + size(b.name))`。
因此：#752 已为 `scScriptInstance`/`UICamera` 自动补上 `UIWnd` 基类，IDB 17:41:55 实测 bases 非空；这两类**不需要人工加 `base_size`**。17:47/17:48 codegen 后已实测生效：`pal3/src/Misc/scScriptInstance.h:13 class scScriptInstance : public UIWnd` 无 `_tail_000[68]`；`pal3/src/UI/UICamera.h:7 class UICamera : public UIWnd` 无 `_gap_000[68]`、首个自有成员 `m_unk_0x44` 在 0x44；`layout_probe UICamera` drift=0。

复跑命令：
```bash
python3 tools/layout_probe.py scScriptInstance UICamera GameObject CEffTime CEffTemplate CEffCamera
python3 - <<'PY'
import json
for n in ['scScriptInstance','UICamera','GameObject','CEffTime','CEffTemplate','CEffCamera']:
 c=json.load(open('asm/pal3/ida_structs.json')).get(n,{})
 print(n,'size',c.get('size'),'bases',c.get('bases'),'base_size',c.get('base_size'))
PY
```

## §2 逐类

### scScriptInstance
- 文件/行：`data/annotations/structs/scScriptInstance.json:3`。annotation/IDB size=`68/68`；PDB 参考=`84`；bases=`UIWnd(68)`；IDB bases=`[{"name":"UIWnd","offset":0}]`。
- 证据：
  - data/annotations/structs/scScriptInstance.json:3 binary_size=68
  - data/annotations/structs/scScriptInstance.json 的 size_evidence 明确「84→68(=UIWnd基尺寸，无自有数据成员)」
  - pal3/src/Misc/scScriptInstance.h:14 _tail_000[68]（**rev3 时 17:2x 旧头快照**；base 已声明 UIWnd，tail 是重复基区）
  - tools/layout_probe.py scScriptInstance（rev3 旧头）→ 首个分歧 _tail_000 0→68
  - **17:47/17:48 codegen 后**：`pal3/src/Misc/scScriptInstance.h:13 class scScriptInstance : public UIWnd`，无 `_tail_000[68]`；`layout_probe scScriptInstance` → `no annotated-offset members parsed`（派生已生效）
  - data/annotations/structs/UIWnd.json binary_size=68
  - UIWnd ctor 0x00445AA0: 0x00445ad4 `mov DWORD PTR [esi+0x40],eax`（vptr 后最大写 +0x40；类尺寸 68=0x44 的末 4B 对齐，派生首个自有成员 0x44 紧接）
  - `asm/pal3/ida_structs.json:scScriptInstance` (17:41:55) `bases=[UIWnd]`、size=68；#752 后 bases 不再被清空
  - `pipeline/ida/apply_annotations.py:527-537` `_guard_base_class()`：bases 有值且无 base_size 时从基类注解尺寸派生并保留继承
  - `pipeline/gen/stages/emit_headers.py:3122-3139`：base_size=max(b.offset + size(b.name)) 从 IDB `bases[]`+基类 `size` 计算
  - UIEmote ctor 0x0044E530（133B）`[esi+0x44]=0x56B044` 是 UIEmote 自成员；scScriptInstance 无独立 ctor，本类为 UIEmote 基子对象，`bases_note` 引用该序列只能作 UIEmote 布局旁证，不能称 scScript ctor
- **结论：无需人工添加（#752 自动派生 base_size=68）**
- 层：#752 `_guard_base_class()` 已从 UIWnd 注解尺寸派生 68；当前 IDB bases=[UIWnd] 非空，继承已保留；`emit_headers.py:3122-3139` 再从 IDB bases+基类 size 算 base_size。人工 base_size 不再必要。
- 行级动作：无：不改 annotation；重跑 codegen 验证自动派生结果
- 加/派生后预期：IDB `bases=[UIWnd]` + `UIWnd.size=68` ⇒ emit_headers base_size=68；自动删 _tail_000；无自有成员；若 codegen 后仍有 tail，另开生成器卡
- 预期影响符号：
  - `scScriptInstance::force2end @0x004B2BF0 (PDB PAL3A 参考，PAL3 无同名代码)/33B`
  - `scScriptInstance::jmpto @0x004B2E60 (PDB PAL3A 参考)/83B`
- 风险：低；但当前生成头早于 #752 后的 IDB，必须 apply/export→codegen 复跑验证；本卡不跑
- PDB 对账：PDB PAL3A size=84，与 PAL3 binary_size=68 不一致；DSH 铁律 PDB 只作参考，不据此改

### UICamera
- 文件/行：`data/annotations/structs/UICamera.json:120`。annotation/IDB size=`636/636`；PDB 参考=`4`；bases=`UIWnd(68)`；IDB bases=`[{"name":"UIWnd","offset":0}]`。
- 证据：
  - data/annotations/structs/UICamera.json:120 binary_size=636
  - data/annotations/structs/UICamera.json:194 bases=[UIWnd@0]
  - pal3/src/UI/UICamera.h:8 char _gap_000[68]; // +0x0（**rev3 时 17:2x 旧头快照**）
  - pal3/src/UI/UICamera.h:9 char m_unk_0x44[57]; // +0x44（首个自有成员声明在0x44=UIWnd基末端；旧头快照）
  - tools/layout_probe.py UICamera（rev3 旧头）→ 首个分歧 _gap_000 0→68
  - **17:48 codegen 后**：`pal3/src/UI/UICamera.h:7 class UICamera : public UIWnd`，无 `_gap_000[68]`；首个自有成员 `m_unk_0x44` 在 0x44；`layout_probe UICamera` → `ann_size=636 drift=0 OK`
  - data/annotations/structs/UIWnd.json binary_size=68
  - UIWnd ctor 0x00445AA0: 0x00445ad4 `mov DWORD PTR [esi+0x40],eax`（vptr 后最大写 +0x40；类尺寸 68=0x44 的末 4B 对齐，派生首个自有成员 0x44 紧接）
  - `asm/pal3/ida_structs.json:UICamera` (17:41:55) `bases=[UIWnd]`、size=636；#752 后 bases 不再被清空
  - `pipeline/ida/apply_annotations.py:527-537` 自动派生 + `emit_headers.py:3122-3139` 从 IDB bases[] 计算 base_size
  - UICamera 首个自有成员两处访问：`0x420d18 mov al,[esi+0x7d]`、`0x420d23 test BYTE PTR [esi+0xa0],0x2`（均在 UIWnd 基区 0x44 之后）
- **结论：无需人工添加（#752 自动派生 base_size=68）**
- 层：#752 自动派生；当前 IDB bases=[UIWnd] 非空，`emit_headers` 从 IDB bases+UIWnd.size=68 计算 base_size。人工 base_size 不再必要。
- 行级动作：无：不改 annotation；重跑 codegen 验证自动派生结果
- 加/派生后预期：IDB `bases=[UIWnd]` + `UIWnd.size=68` ⇒ base_size=68；**17:48 实测已从旧头 0x88 回到 0x44、drift=0**；其余成员 -0x44
- 预期影响符号：
  - `UICamera::IsPointVisible(float,char*) @0x0041A070/210B`
  - `UICamera::FindNearest(int) @0x00420CD0/374B`
  - `UICamera::FindVisible(float) @0x00420E50/215B`
  - `UICamera::FindNearestTarget(void*) @0x004230D0/508B`
- 风险：低：17:48 codegen 后生成头已无 `_gap_000`、首个成员 0x44、drift=0；后续回归 4 个 UICamera 方法（本卡不跑）
- PDB 对账：PDB PAL3A pdb_size=4 与 PAL3 binary_size=636 差异大，仅参考；bases 证据以生成头/基类尺寸为准

### GameObject
- 文件/行：`data/annotations/structs/GameObject.json:3`。annotation/IDB size=`4/4`；PDB 参考=`None`；bases=`Object(56)`；IDB bases=`null`。
- 证据：
  - data/annotations/structs/GameObject.json:3 binary_size=4
  - data/annotations/structs/GameObject.json:25 bases=[Object@0]；bases_note=slot2=0x4af760=Object slot2 指纹
  - pal3/src/Misc/GameObject.h:6 class GameObject : public Object
  - pal3/src/Misc/GameObject.h:8 _tail_000[4]; // +0x0
  - tools/layout_probe.py GameObject → 首个分歧 _tail_000 0→56（=Object 尺寸）
  - data/annotations/structs/Object.json binary_size=56
  - PDB 无 GameObject 记录（不能作证）
  - Object ctor 0x00411BA0 仅写 vptr，无成员初始化指令；GameObject ctor 0x0056A9C0 是 .rdata/写表地址，identity size=null（无代码体）
  - #752 后 `ida_structs.json` 当前 **无 GameObject 条目**（size/bases=null），自动派生未覆盖
  - `Object` 类无 ctor 成员写指令；`GameObject` 0x0056A9C0 是写表地址、identity size=null
- **结论：证据不足（候选56；不当落地）**
- 层：bases=Object56(slot指纹) 但 binary_size=4；IDB 当前无 GameObject 记录(bases=null)；Object 无 ctor 成员写指令，GameObject ctor 0x56A9C0 是 .rdata 写表不是代码 ⇒ 缺“基类子对象实际尺寸”的二进制直证
- 行级动作：无：证据不足，不硬给 base_size；另卡取证后才可落地
- 加/派生后预期：若按 bases/生成头可推 56，但 binary_size=4、IDB 无记录、无 ctor 三者冲突；本卡不给落地
- 预期影响符号：
  - `GameObject::GameObject @0x0056A9C0（注解 ctor，地址在 .rdata/写表，不是可执行体）`
  - `Object 的方法 @0x00411B80/32B、@0x00411BB0/32B（identity：Object/Role）`
- 风险：高：证据不足；不能把 PDB/生成头当唯一证据
- PDB 对账：PDB 无 GameObject；Object=56、UIWnd=68 仅作基类参考

### CEffTime
- 文件/行：`data/annotations/structs/CEffTime.json:5`。annotation/IDB size=`4/4`；PDB 参考=`48`；bases=`CTaskTpl_tagEffTaskParam_CEffTime(36)`；IDB bases=`null`。
- 证据：
  - data/annotations/structs/CEffTime.json:5 binary_size=4（note=estimated for IDB compat）
  - data/annotations/structs/CEffTime.json:8 bases=[CTaskTpl...@0]
  - pal3/src/Misc/CEffTime.h:6 _tail_000[4]（无 base 声明，scalar wrapper4）
  - tools/layout_probe.py CEffTime → 4/4 drift0
  - PDB PAL3A CEffTime size=48，bases=CEffObj+CTaskTpl（与注解 base 不同）
  - #752 后 `ida_structs.json` 当前无该类条目（size/bases=null），自动派生未覆盖
  - 无基类 ctor 写表、无派生类首成员写入指令；只能判「证据不足（缺 ctor/基类尺寸直证）」
- **结论：证据不足（候选36；不当落地）**
- 层：基类标注36 > 本类 binary_size=4（note=estimated for IDB compat）；IDB 当前无该类记录；生成头 scalar wrapper4、无 base；基类 CTaskTpl ctor 写表/派生首成员均无二进制证据
- 行级动作：无：证据不足，不硬给 base_size；另卡取证后才可落地
- 加/派生后预期：本卡不改；若强行加 base_size36 会得 class36，与 binary_size4/scalar wrapper 冲突
- 预期影响符号：
  - `PDB 参考: CEffTime::Init @0x00609DFA/20B`
  - `PDB 参考: CEffTime::Render @0x00609E8B/11B`
  - `PDB 参考: CEffTemplate::Init @0x00607DC6/20B`
  - `PDB 参考: CEffCamera::Render @0x005D58F0/11B`
- 风险：高：证据不足；PDB48/bases 与注解不同，不能单独作证
- PDB 对账：PDB PAL3A 48B/bases=CEffObj+CTaskTpl 与本树 4B/CTaskTpl 不同；不能单独作证

### CEffTemplate
- 文件/行：`data/annotations/structs/CEffTemplate.json:5`。annotation/IDB size=`4/4`；PDB 参考=`48`；bases=`CTaskTpl_tagEffTaskParam_CEffTemplate(36)`；IDB bases=`null`。
- 证据：
  - data/annotations/structs/CEffTemplate.json:5 binary_size=4（note=estimated for IDB compat）
  - data/annotations/structs/CEffTemplate.json:8 bases=[CTaskTpl...@0]
  - pal3/src/Misc/CEffTemplate.h:6 _tail_000[4]（无 base 声明，scalar wrapper4）
  - tools/layout_probe.py CEffTemplate → 4/4 drift0
  - PDB PAL3A CEffTemplate size=48，bases=CEffObj+CTaskTpl（与注解 base 不同）
  - #752 后 `ida_structs.json` 当前无该类条目（size/bases=null），自动派生未覆盖
  - 无基类 ctor 写表、无派生类首成员写入指令；只能判「证据不足（缺 ctor/基类尺寸直证）」
- **结论：证据不足（候选36；不当落地）**
- 层：基类标注36 > 本类 binary_size=4（note=estimated for IDB compat）；IDB 当前无该类记录；生成头 scalar wrapper4、无 base；基类 CTaskTpl ctor 写表/派生首成员均无二进制证据
- 行级动作：无：证据不足，不硬给 base_size；另卡取证后才可落地
- 加/派生后预期：本卡不改；若强行加 base_size36 会得 class36，与 binary_size4/scalar wrapper 冲突
- 预期影响符号：
  - `PDB 参考: CEffTime::Init @0x00609DFA/20B`
  - `PDB 参考: CEffTime::Render @0x00609E8B/11B`
  - `PDB 参考: CEffTemplate::Init @0x00607DC6/20B`
  - `PDB 参考: CEffCamera::Render @0x005D58F0/11B`
- 风险：高：证据不足；PDB48/bases 与注解不同，不能单独作证
- PDB 对账：PDB PAL3A 48B/bases=CEffObj+CTaskTpl 与本树 4B/CTaskTpl 不同；不能单独作证

### CEffCamera
- 文件/行：`data/annotations/structs/CEffCamera.json:5`。annotation/IDB size=`4/4`；PDB 参考=`48`；bases=`CTaskTpl_tagEffTaskParam_CEffCamera(36)`；IDB bases=`null`。
- 证据：
  - data/annotations/structs/CEffCamera.json:5 binary_size=4（note=estimated for IDB compat）
  - data/annotations/structs/CEffCamera.json:8 bases=[CTaskTpl...@0]
  - pal3/src/Misc/CEffCamera.h:6 _tail_000[4]（无 base 声明，scalar wrapper4）
  - tools/layout_probe.py CEffCamera → 4/4 drift0
  - PDB PAL3A CEffCamera size=48，bases=CEffObj+CTaskTpl（与注解 base 不同）
  - #752 后 `ida_structs.json` 当前无该类条目（size/bases=null），自动派生未覆盖
  - 无基类 ctor 写表、无派生类首成员写入指令；只能判「证据不足（缺 ctor/基类尺寸直证）」
- **结论：证据不足（候选36；不当落地）**
- 层：基类标注36 > 本类 binary_size=4（note=estimated for IDB compat）；IDB 当前无该类记录；生成头 scalar wrapper4、无 base；基类 CTaskTpl ctor 写表/派生首成员均无二进制证据
- 行级动作：无：证据不足，不硬给 base_size；另卡取证后才可落地
- 加/派生后预期：本卡不改；若强行加 base_size36 会得 class36，与 binary_size4/scalar wrapper 冲突
- 预期影响符号：
  - `PDB 参考: CEffTime::Init @0x00609DFA/20B`
  - `PDB 参考: CEffTime::Render @0x00609E8B/11B`
  - `PDB 参考: CEffTemplate::Init @0x00607DC6/20B`
  - `PDB 参考: CEffCamera::Render @0x005D58F0/11B`
- 风险：高：证据不足；PDB48/bases 与注解不同，不能单独作证
- PDB 对账：PDB PAL3A 48B/bases=CEffObj+CTaskTpl 与本树 4B/CTaskTpl 不同；不能单独作证

## §3 可落地顺序（给下张卡）
1. **已验证：派生已生效**：17:47/17:48 codegen 后 `scScriptInstance.h` 无 `_tail_000[68]`、`UICamera.h` 无 `_gap_000[68]`，`layout_probe UICamera` drift=0；`#753` 不再需要“仅验证”动作。后续只需常规回归（4 个 UICamera 函数）。不要先加 `base_size`。
2. **GameObject 另卡取证**：先补 `Object` 子对象实际尺寸（`Object` 无 ctor 成员写；`GameObject` ctor 是写表）或确认 `GameObject` 是空壳接口；没有直证就不落。
3. **CEff 三件另卡**：补 `CTaskTpl_tagEffTaskParam_*` 基类 ctor 写表或派生首成员写指令；没有直证就不落。
4. **不要在 #753 加任何 base_size**：当前 `bases` 已由 #752 保留，人工重复加可能冲突；本卡零 annotation 改动。

## §4 边界
- 只读：未改 `data/annotations/**`、`pal3/src/**`、`pipeline/**`；未跑 apply/export/codegen/probe。
- `scScriptInstance` 的 `bases_note` 仍引用 `0x44E530`（UIEmote ctor）的写表序列；该序列不能作为 scScript ctor 证据，只能作 UIEmote 基子对象布局旁证。本卡不改 note，只记录归属澄清。
- `_tail_000[68]`/`_gap_000[68]` 与 layout_probe 旧读数均为 **rev3 时 17:2x 旧头快照**；17:47/17:48 codegen 后已消失，`UICamera` drift=0，派生已生效；本卡不跑新的 codegen。

## §5 复跑
```bash
python3 tools/layout_probe.py scScriptInstance UICamera GameObject CEffTime CEffTemplate CEffCamera
python3 -m json.tool data/status/base_size_candidates.json >/dev/null
wc -l docs/audit/2026-12-14-base-size-6classes.md
```
