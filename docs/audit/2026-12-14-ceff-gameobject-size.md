# #761 4 个「binary_size=4 装不下基类」的类：真实尺寸与基类子对象定界

> 只读取证；未改 annotations / `pal3/src` / pipeline，未跑 codegen。
> 交付：本文件 + `data/status/ceff_geometry.json`（4 行）。

## §0 结论

**4 类均判 C（证据不足），不落 base_size。**

| 类 | 注解 `binary_size` | 注解 `bases` | IDB | PDB 参考 | 真实尺寸候选 | 结论 |
|---|---:|---|---|---:|---:|---|
| `GameObject` | 4 | `Object@0`（56） | 无条目 | 无 | 60（56+4） | **C** |
| `CEffTime` | 4 | `CTaskTpl_tagEffTaskParam_CEffTime@0`（36） | 无条目 | union 48；`CEffObj@0` 12 + `CTaskTpl@12` 36 | 48 | **C** |
| `CEffTemplate` | 4 | `CTaskTpl_tagEffTaskParam_CEffTemplate@0`（36） | 无条目 | union 48；`CEffObj@0` 12 + `CTaskTpl@12` 36 | 48 | **C** |
| `CEffCamera` | 4 | `CTaskTpl_tagEffTaskParam_CEffCamera@0`（36） | 无条目 | union 48；`CEffObj@0` 12 + `CTaskTpl@12` 36 | 48 | **C** |

候选值的来源只能到**注解字段/PDB**，没有一条满足本卡“`operator new(N)` 立即数，或 ctor 最大写偏移 + 最后一个成员宽度”的二进制要求，因此不能落 `base_size`。
另：`GameObject._size_note` 明确 4 是“几何最小界/根 vptr 位”，不是完整对象尺寸；`_vtables_removed` 又说 0x56A9C0=Role 主表、GameObject 原生表被合并——这两条都不支持把它当 60B 类。

## §1 人口与口径

- 人口固定 4 类：`GameObject`、`CEffTime`、`CEffTemplate`、`CEffCamera`。
- 注解：`data/annotations/structs/<Cls>.json`（当前 `binary_size=4`、`base_size` 缺失、`bases` 单条）。
- 当前 `asm/pal3/ida_structs.json`：4 类均无条目（IDB `size`/`bases` 为 null；`bases` 不是空数组，是“条目缺失”）。
- PDB：`data/pdb/pdb_export.json` 是 **PAL3A** 参考；`CEff*` 为 `kind=union,size=48`，`bases` 两段；`GameObject` 无记录。
- 当前树**没有** `pal3/src/Misc/GameObject.h`（全仓 `grep "class GameObject"` 0 命中）；`CEffTime/CEffTemplate/CEffCamera` 只在 `pal3/src/Misc/CTaskTpl_tagEffTaskParam_<Cls>.h:7` 有 `class <Cls>;` 前向声明，**没有生成类头**。
- 因此不能把“生成头 `_tail_000[4]`”当四类尺寸来源；`_tail_000` 只出现在别的类（如 `CAccelCentripetalPolicy.h:7`）。

## §2 逐类证据

### 2.1 `GameObject`

**注解/IDB/PDB**
- `data/annotations/structs/GameObject.json:3`：`binary_size=4`。
- `data/annotations/structs/GameObject.json:25`：`bases=[{name:"Object",offset:0}]`，`base_size` 缺失；`bases_note` 只给“表 slot2=0x4af760=Object slot2 指纹”。
- `asm/pal3/ida_structs.json`：无 `GameObject` 条目（`size=null`、`bases=null`）。
- PDB：无 `GameObject` 记录；`Object` PDB `size=56` 仅作参考，不是本镜像 ctor 写指令证据。

**二进制证据**
- `GameObject` 注解 ctor `0x0056A9C0` 在 `data/status/_disasm_cache.txt` 的实际内容是 `.rdata` vtable/写表地址，不是可执行函数入口；`function_identity` 该行 `size=null`。
- `0x00411BA0` 的归属存在分歧：注解/identity 是 `PalScriptBlendTimer`（7B），PDB 的 `Object` 地址在 PAL3A 地址域，不能同址互证；它只有 7B、无成员尺寸写，不能用来反推 `Object=56`。
- `Role` ctor `0x00411900` 的 `0x00411965 mov [esi],0x56a9cc` / `0x00411972 mov [esi+0x38],0x56a9c0`：按注解，`0x56A9C0` 是 **Role 主表**（`Role.json vtables[0].address=0x0056a9c0`），Role ctor 在 `this+0x38` 写它 ⇒ **`+0x38` 是承载该主表的次基/子对象**，具体类待 UDT 读回；`0x56A9C0` 不是 GameObject ctor 体。`PalScriptWaitObj` 的 vtable 是 `0x0056afa4`（3 槽），不是 `0x56A9C0`。
- 全量 `asm/pal3/decomp/*.json` 与 `_disasm_cache.txt` 中，没有 `GameObject` 的 `operator new(0x3c)`/`operator new(60)` 调用点，也没有派生 ctor 写 `[this+0x38]..[this+0x3b]` 的指令。

**候选**
- 若注解 `bases=Object@0` 为真，按 C++ 布局 `Object 56 + tail 4 = 60`；基类子对象 `0x0..0x37`，自有尾 `0x38..0x3b`。
- 但这只是**布局算术**；`binary_size=4`、IDB 无条目、没有 ctor 写尾，三者不能互证。

**结论：C。缺什么**
1. `GameObject` 的分配点（`operator new(60)` 或等价）或派生 ctor 写 `[this+0x38]` 的指令；
2. `Object` 基类子对象 56B 的二进制直证（当前只有 PDB）。

**若落地预期影响的符号（仅候选，不落）**
- `GameObject::GameObject @0x0056A9C0`（当前注解 ctor，地址是表不是代码）；
- `Object` 方法 `0x00411B80`、`0x00411BB0`（identity）。

### 2.2 `CEffTime` / `CEffTemplate` / `CEffCamera`

三类结构相同，合并说明，逐类 JSON 行分开。

**注解/IDB/PDB**
- 三个 `<Cls>.json` 的 `binary_size` 均为 4，`base_size` 缺失，`bases` 只有 `CTaskTpl_tagEffTaskParam_<Cls>@0`（36B）。
- 当前树没有 `<Cls>.h`；`pal3/src/Misc/CTaskTpl_tagEffTaskParam_<Cls>.h:7` 仅有 `class <Cls>;` 前向声明。
- IDB 三类均无条目（`size=null`、`bases=null`）。
- PDB PAL3A 三类均为 `kind=union,size=48`，`bases` 为：
  - `CEffObj` @0，size 12；
  - `CTaskTpl<tagEffTaskParam, ulong (__thiscall <Cls>::*)(ulong)>` @12，size 36。

**二进制证据**
- 三类均没有 `operator new(0x30)`/`operator new(48)` 的调用点可归到 `<Cls>`；全解压中 `0x30` 分配只落到 `CEffSParticle`/`CEffQuake`/`CEffShock`（48B）等，不能把同尺寸当成同一类。
- PAL3 镜像没有 `<Cls>::<Cls>` 的代码入口（PDB 的 `CEffTime::CEffTime 0x00609D24`、`CEffTemplate::CEffTemplate 0x00607CF0`、`CEffCamera::CEffCamera 0x005D5784` 都在 PAL3A 地址域，`_disasm_cache` 无对应行）。
- 当前没有生成类头，无法用“生成头是否声明基类”判断；只能按 IDB/PDB/注解做 C 结论。

**候选**
- PDB 参考给出 `48`，边界为 `CEffObj 0x0..0xB` + `CTaskTpl 0xC..0x2F`。
- 但注解 `bases` 只有 `CTaskTpl@0`，与 PDB 的 `CEffObj@0 + CTaskTpl@12` 不一致；直接用 PDB 落 48 会把“两个基类”和“偏移 12”一起猜进去，违反本卡“二进制直证”要求。

**结论：C。缺什么**
1. PAL3 镜像内三类的 ctor 入口或 `operator new(48)` 调用点；
2. `CEffObj`@0 与 `CTaskTpl`@12 两个基类子对象边界的写/取址指令。

**若落地预期影响的符号（仅候选，不落）**
- PDB 参考 `CEffTime::Init 0x00609DFA` / `CEffTime::Render 0x00609E8B`；
- PDB 参考 `CEffTemplate::Init 0x00607DC6` / `CEffTemplate::Render 0x00607E6C`；
- PDB 参考 `CEffCamera::Init 0x005D585A` / `CEffCamera::Render 0x005D58F0`。


### 2.4 checklist2：命中/未命中操作数指针

| 类 | 指令（原文） | 操作数指针类型 | first_disp | first_val | 与源码对 | 命中 |
|---|---|---|---:|---|---|---|
| `GameObject` | `0x00411972 mov DWORD PTR [esi+0x38],0x56a9c0` | `this+0x38` vptr write | `0x38` | `0x56a9c0` | Role ctor `0x00411900`：`+0x38` 是 `0x56A9C0`（Role 主表）的承载次基/子对象，具体类待 UDT 读回 | **未命中**（不是 GameObject） |
| `GameObject` | `0x00411965 mov DWORD PTR [esi],0x56a9cc` | `this+0` vptr write | `0x0` | `0x56a9cc` | Role ctor：写 Role 自身 vptr | **未命中** |
| `CEffTime` | N/A | 全量 decomp/raw 无该类操作数写 | N/A | N/A | 无 ctor/基类写 | **未命中** |
| `CEffTemplate` | N/A | 全量 decomp/raw 无该类操作数写 | N/A | N/A | 无 ctor/基类写 | **未命中** |
| `CEffCamera` | N/A | 全量 decomp/raw 无该类操作数写 | N/A | N/A | 无 ctor/基类写 | **未命中** |

> “命中”指指令的 `this`/基址确实属于该类且偏移落在该类布局内；上表没有一条命中。`first_disp/first_val` 是 `layout_probe` 的首个分歧偏移/值；四类当前无生成头，`layout_probe` 均返回 `header not found`，因此表中 N/A 不是漏测。

## §3 已做的否定性检索（可复跑）

```bash
# 1) 注解/IDB 现状
python3 - <<'PY'
import json
for c in ['GameObject','CEffTime','CEffTemplate','CEffCamera']:
 d=json.load(open(f'data/annotations/structs/{c}.json'))
 print(c, d.get('binary_size'), d.get('bases'), d.get('base_size'))
PY

# 2) decomp 中四类的 operator new
grep -R "operator new(0x3c\|operator new(0x30\|operator new(48\|operator new(60" asm/pal3/decomp | grep -E 'GameObject|CEffTime|CEffTemplate|CEffCamera' || true

# 3) raw 中 0x3c 新分配（人工核调用点，未发现 GameObject）
grep -n "push.*0x3c" data/status/_disasm_cache.txt

# 4) PDB 参考（PAL3A，不是本镜像入口）
python3 - <<'PY'
import json
for c in json.load(open('data/pdb/pdb_export.json'))['classes']:
 if c['name'] in ['GameObject','CEffTime','CEffTemplate','CEffCamera','Object','CEffObj']:
  print(c['name'], c.get('kind'), c.get('size'), c.get('bases'))
PY
```

## §4 判据小结

- **A** 需要同时有 `binary_size=N` 与 `base_size=M` 的二进制直证；四类均缺。
- **B**（bases 判定本身错）需要能给出替代基类/无基类的二进制证据；当前 PDB 只对 `CEff*` 给出“两基类”参考，PAL3 镜像无 ctor，不能据此改注解。
- **C** 是本卡唯一可辩护的结论：候选值已给（GameObject 60；CEff* 48），但均未达到“可落地”的门槛。

## §5 交付边界

- 只新增本文件与 `data/status/ceff_geometry.json`；未改任何注解、`pal3/src` 或 pipeline，未跑 codegen。
- 未把 PDB PAL3A 地址当本镜像函数入口；未把 `0x56A9C0` 的 `.rdata` 表地址当 GameObject ctor 体。
