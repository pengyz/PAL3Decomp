# 13 条 advisory 定谳：N20a 压制态 4 / C9 折叠名 4 / N15 无 ctor 证据 5

- 卡：#310（只读，写域仅本文件）
- 基线：`check_annotations` 尾行 `0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`probe_census.json` `generated_at 2026-12-02T18:10:58`，`total 229 / ok 168 / fail_own 61`。
- 结论先行：13 条中 **N20a 4 条全部「保留压制、不撤」**；**C9 4 条全部「不折叠、保留现名」**（RoleSystem 另附「表本身异常」的口径说明）；**N15 5 条全部「ctor 写表站点存在、属 ctor 未标注」**（PalScriptWaitObj 是基类子对象写表特例）。
- 本卡不跑 codegen/probe/match，不改 `data/annotations/`。

## 1. N20a：删除式被压制是否成立（4 类）

WARN 原文（`check_annotations` 输出）：
`N20a[CCBUI]:0x00516100 del 压制态 L1 载体`、`N20a[SkillUI]:0x00525520`、`N20a[UIAnimateCtrlEX]:0x00452830`、`N20a[UISceneFrm]:0x00459240`。

### 1.1 表地址与写表站点（读表 + 写者）

| 类 | vtable | 槽0（本卡核对点） | ctor 写表 | dtor 写表 |
|---|---|---|---|---|
| CCBUI | 0x5704A8 | **0x445E70 ShowClipped**（不是 0x516100） | 0x5160CC `c7 06 a8 04 57 00` | 0x51613D 同指令 |
| SkillUI | 0x5706CC | 0x445E70 | 0x52543B `c7 06 cc 06 57 00` | 0x52555D |
| UIAnimateCtrlEX | 0x56B1DC | 0x445E70 | 0x452806 `c7 06 dc b1 56 00` | 0x45286D |
| UISceneFrm | 0x56B394 | 0x445E70 | 0x4591F0 `c7 06 94 b3 56 00` | 0x45927D |

四张表的完整槽位（`python3` 直读 `original/PAL3.exe`，文件偏移 = VA − 0x400000）：

- `0x5704A8`：`[0x445E70, 0x43DDF0, 0x518E30, 0x5164D0, 0x445B90, 0x516100, 0x43D7A0]`
- `0x5706CC`：`[0x445E70, 0x526660, 0x526740, 0x43DE40, 0x445B90, 0x525520, 0x526A40]`
- `0x56B1DC`：`[0x445E70, 0x452AA0, 0x452D30, 0x445C10, 0x445B90, 0x452830, 0x452DA0]`
- `0x56B394`：`[0x445E70, 0x45A490, 0x45A4F0, 0x459360, 0x445B90, 0x459240, 0x45A600]`

**关键事实：被 N20a 点名的 0x516100/0x525520/0x452830/0x459240 都在槽 5（删除式析构），不是槽 0。** 槽 0 都是 `0x445E70`（ShowClipped），所以「槽0 是否指向删除式」这一检验对四类都是否；删除式本身是虚析构槽的正常形态。

### 1.2 完整形是否存在且已出定义

| 类 | 删除式 | 完整形 | 已出定义源 |
|---|---|---|---|
| CCBUI | 0x516100 | 0x516120 | `pal3/src/Combat/CCBUI.cpp:69 CCBUI::~CCBUI()` |
| SkillUI | 0x525520 | 0x525540 | `pal3/src/Misc/SkillUI.cpp:129` |
| UIAnimateCtrlEX | 0x452830 | 0x452850 | `pal3/src/Misc/UIAnimateCtrlEX.cpp:103` |
| UISceneFrm | 0x459240 | 0x459260 | `pal3/src/Misc/UISceneFrm.cpp:32` |

删除式体均为「`call 完整形` → `test byte ptr [esp+8],1` → `call 0x541D10`（operator delete）→ `ret 4`」；完整形体写 vptr 后清子对象。四类的 plan 条目均为 `decision=exclude, reason=declaration_only, rule=compiler_product`（`data/annotations/decompile_plan/entity_decisions.json`）。

### 1.3 裁决

**保留压制，不撤任何字段。** 删除式是编译器由虚析构合成的第二个入口（`??_G` 形态），完整形已出定义源；压制它避免重复发射（O5 架构下压制与配对正交，advisory 仅计数）。若强行撤销压制：预期 `N20a 4→0`，但生成器会额外发射四个删除式定义，存在与完整形/operator delete 路径重复或字节漂移的风险；收益仅是计数归零，不建议。

**若落地将改**：无（本卡不改）。若未来要撤，涉及四个类的 `entity_decisions.json` 条目（删 `decision=exclude`）与四个完整形方法的 `declaration_only` 标记。

## 2. C9：折叠载体名与链律名不一致（4 条）

WARN 原文：`RoleSystem:0x004209e0 slot6 本=ResetState 基=OnMessage`、`UIEmote:0x0044ab00 slot1 本=GetType 基=Render`、`UIEmote:0x0044e980 slot5 本=OnVisible 基=~UIWnd`、`UIEmote:0x0044eb40 slot0 本=Reset 基=ShowClipped`。

### 2.1 RoleSystem 0x004209E0（slot6）

表 `0x56AAD8` 原始 dword：
`[0x4202F0, 0x4202A0, 0x420270, 0x4208A0, 0x4202A0, 0x420430, 0x4209E0, 0x4202A0, 0x420910, 0x41400000]`。

- `0x4209E0` 体（11B）：`mov dword ptr [ecx+0x10],0` → `jmp 0x4202F0`。
- 基类 OnMessage `0x445D10` 体：`xor eax,eax; ret 0xc`。
- 地址不相等（0x4209E0 ≠ 0x445D10），体首指令不同（`mov` vs `xor`）。

**不折叠**。0x4209E0 是先清 `+0x10` 再尾调 0x4202F0 的包装，语义上更接近「ResetState 覆盖 OnMessage 槽」；保留现名 `ResetState`。

### 2.2 UIEmote 三条（MI 次表）

表 `0x56B044` 原始 dword（12 项）：
`[0x44EB40, 0x44AB00, 0x4AF760, 0x445E70, 0x445CD0, 0x44E980, 0x445C10, 0x445B90, 0x44E5C0, 0x445D10, 0x41400000, 0x0]`。

- `0x44EB40`（slot0）：`sub ecx,0x44` → `jmp 0x44E5C0`；这是 **MI 次表 adjustor thunk**（`this` 从 GameObject 子对象 +0x44 调回主对象），目标是槽8 的删除式 `??_GUIEmote@@UAEPAXI@Z`（0x44E5C0，30B）。
- `0x44AB00`（slot1）：`mov eax,[ecx-0xc]; ret` 的 getter，与基类 Render(0x445CD0) 地址/体都不同。
- `0x44E980`（slot5）：`push esi; mov esi,ecx; mov eax,[esi+0x38]…` 的可见性行为，与基类 `~UIWnd`(0x445B20) 不同。

三条地址均与其「基类同名」地址不相等、体首指令不同，**不折叠**；保留现名。C9 的「slot 名与基类不同」提示来自基类表映射，而本表是 `scScriptInstance@0` + `GameObject@0x44` 的**次表**，基类按偏移映射本身不成立（WARN 未做 MI 偏移感知），属于**规则口径缺口**，不是注解错误。

**若落地将改**：无（本卡不改）。建议后续给 C9 加「bases 偏移>0 的次表跳过链律比较」豁免，或在 WARN 中标注 `mi_secondary=true`；这不改变任何方法名。

### 2.3 RoleSystem 表本身异常（与 C9 交叉的额外结论）

`0x56AAD8` 槽0=`0x4202F0` 体是「清 +4/+8/+0xC 的 reset」而不是析构（无 vptr 写、无 operator delete、无 `??_G` 尾调）；槽 1/3/5/7 重复 `0x4202A0`；全文件未找到 ctor 写 `0x56AAD8` 的站点。⇒ 该表**不是标准 vtable**，更像分发表/历史残留；本卡只报口径，不据此改 C9 名字。若要定谳表归属，需单开写卡（#311 已就表异常立案）。

## 3. N15：有 vtable 无 ctor 证据（5 类）

WARN 原文：`N15[advisory普查]: 5个有vtable类无ctor证据=伪造候选(身份案队列): CCBUICtrl,PalScriptWaitObj,ScreenEffectRingNode,SkillUI,SwordUI`。

`data/status/ctor_evidence_registry.json` 共 152 类，schema 为 `{sources:[...], addr}`；五类均不在册。判定标准（`pipeline/check_annotations.py` N15 段）：IDB 有 vtable 的类若不在 registry ⇒ warn。

| 类 | vtable | 写表站点 | 写者函数 | 判定 |
|---|---|---|---|---|
| CCBUICtrl | 0x5704C8 | 0x51933C `mov [esi],0x5704C8` | ctor 0x519310（size 73） | ctor 未标注 |
| ScreenEffectRingNode | 0x56F580 | 0x4BEF01 `mov [edi],0x56F580` | ctor 0x4BEE60（size 193） | ctor 未标注 |
| SkillUI | 0x5706CC | 0x52543B `mov [esi],0x5706CC` | ctor 0x525120（size 927） | ctor 未标注 |
| SwordUI | 0x56F29C | 0x4A75A7 `mov [esi],0x56F29C` | ctor 0x4A6F10（size 1873） | ctor 未标注 |
| PalScriptWaitObj | 0x56AFA4 | 0x44A7B0 `mov [esi+0x44],0x56AFA4`（基类子对象写） | UICaption ctor 0x44A790 | 基类子对象写表（非无 ctor） |

- 前四类：IDB/反汇编都存在该类 ctor 且写表指令明确，只是 `ctor_evidence_registry.json` 缺条目（历史未登记），不是伪造表。
- PalScriptWaitObj：没有自己的 ctor；0x44A790 的 ctor 把 `0x56AFA4` 写到 UICaption 对象 +0x44 的基类子对象上；IDB 把它记成 size=50 的独立类（`ArraySlots`，此前误归属），因此 registry 无法用「类 ctor 写表」登记。

**裁决**：五类均**保留**（不是伪造表）。
**若落地将改**：
- 前四类在 `data/status/ctor_evidence_registry.json` 补 `sources`（`annotation_flags:addr` 或 `ctor_write_census:0x…`）；
- PalScriptWaitObj 补 `sources` 形如 `base_subobject_write:0x0044A7B0`，或给 N15 加「基类子对象写表」豁免；
- 预期 N15 `5→0`（若四条补登记、一条加豁免）。

## 4. 落地清单与预期读数

| 组 | 条数 | 裁决 | 落点 | 预期 |
|---|---|---|---|---|
| N20a | 4 | 保留压制 | 无（不改） | 计数维持 4 |
| C9 | 4 | 不折叠、保留现名 | 无（建议后续加 MI 次表豁免） | 计数维持 4 |
| N15 | 5 | 保留（4 ctor 未标注 + 1 基类子对象写） | `data/status/ctor_evidence_registry.json` 补 sources（若开写卡） | 5→0 或 5→1 |

本轮不改任何数据文件，故读数不变：`0 new errors + 19 frozen(advisory), 110 warnings — PASS`；census `229/168/61/0`（2026-12-02T18:10:58）。

## 5. 复现命令

```bash
cd /home/peng/workspace/PAL3Decomp
# 1) WARN 原文
python3 pipeline/cli.py check 2>&1 | grep -E 'N20a|N15|C9' 
# 2) 表地址直读（VA-0x400000）
python3 - <<'PY'
import struct
b=open('original/PAL3.exe','rb').read()
for va,n in [(0x5704A8,7),(0x5706CC,7),(0x56B1DC,7),(0x56B394,7),(0x56AAD8,10),(0x56B044,12)]:
    off=va-0x400000
    print(hex(va), [hex(x) for x in struct.unpack_from('<%dI'%n,b,off)])
PY
# 3) 写表站点（反汇编缓存）
grep -nE 'c7 06 (a8 04 57 00|cc 06 57 00|dc b1 56 00|94 b3 56 00)' data/status/_disasm_cache.txt
```

## 6. 边界

- 只新增本文件；未改 `data/annotations/`、`pipeline/`、`pal3/src/`、`include/`。
- 未跑 `codegen`/`probe`/`match`；未触碰 `s4_baseline.json`。
- RoleSystem 表异常只在本文件记录，不在本卡落地；C9 的 MI 次表豁免是规则建议，不实现。
