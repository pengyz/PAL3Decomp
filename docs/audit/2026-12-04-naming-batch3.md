# 命名批次 3：10 条无义名 + dtor 伴生对补证（#242）

- 卡：#242；清单源 `data/status/naming_debt_20261201.json` 的 `next_batch`（开工前实读 10 条，未变）。
- 写域：`data/annotations/structs/*.json`、`data/annotations/functions.json`、本文件。未跑 codegen/match。
- 机器码来源：`data/status/_disasm_cache.txt`；名字来源：`asm/pal3/decomp/*.json` 的 `name` 字段；vtable 槽位来源：`data/annotations/structs/*.json` 的 `vtables[].slots[]`。

## 1. 逐条判定（10 条）

| # | 类 | VA | 现名 | 调用点 | 体形关键指令（原文） | 结论 | 级 |
|---|---|---|---|---|---|---|---|
| 1 | CEffgbParticle | `0x004c9530` | ~~ProcCommonTask_adjthunk~~ → **UpdateFrame_4c8bf0** | 无直接 call（虚分派） | `4c9530 sub ecx,0xc` / `4c9533 jmp 0x4c8bf0`（目标 decomp=`CEffgbParticle::UpdateFrame(float)`） | 虚函数调整 thunk（`this-0xC`），非析构；product_of=`0x004c8bf0` | A |
| 2 | CEffSParticle | `0x004d5850` | ~~Create_adjthunk~~ → **UpdateFrame_4d4fc0** | 无直接 call（虚分派） | `4d5850 sub ecx,0xc` / `4d5853 jmp 0x4d4fc0`（目标 decomp=`CEffSParticle::UpdateFrame(float)`） | 同上；product_of=`0x004d4fc0` | A |
| 3 | CEffGroupNode | `0x004b7310` | `~CEffGroupNode` | 无直接 call；slot0=`vtable 0x56f3c0` | `4b7310 push esi` / `mov esi,ecx` / `call 0x4b7330` / `test BYTE[esp+8],1` / `call 0x541d10`(operator delete) / `ret 4` | ??_G 删除式；伴生 ??1=`0x004b7330`（`mov [ecx],0x56f3c0; jmp 0x4b6fb0`） | A |
| 4 | CEffCallBack | `0x004c2870` | `~CEffCallBack` | 无直接 call；slot0=`vtable 0x56f71c` | `4c2870 push esi` / `mov esi,ecx` / `call 0x4c2890` / `test BYTE[esp+8],1` / `call 0x541d10` / `ret 4` | ??_G；伴生 ??1=`0x004c2890`（写 vptr `0x56f71c/0x56f710/0x56f758`） | A |
| 5 | UIProgressBar | `0x00439110` | `~UIProgressBar` | 无直接 call；**slot5**=`vtable 0x56ac20` | `439110 push esi` / `mov esi,ecx` / `call 0x439130` / `test BYTE[esp+8],1` / `call 0x541d10` / `ret 4` | ??_G 体形 A；伴生 ??1=`0x00439130`（`43914d mov [esi],0x56ac20`）；**slot0 未锚定**：该表 slot0=`0x00445e70` | A（体形）+ C（slot0 缺口） |
| 6 | PalScriptProgressTimer | `0x00438190` | `~PalScriptProgressTimer` | 无直接 call；slot0=`vtable 0x56abd4` | `438190 push esi` / `mov esi,ecx` / `call 0x4381b0` / `test BYTE[esp+8],1` / `call 0x541d10` / `ret 4` | ??_G；伴生 ??1=`0x004381b0`（零 `0xc12b28/2c/30`、写 vptr `0x56a9c0`） | A |
| 7 | CMeteorChain | `0x004cd0a0` | `~CMeteorChain` | **0**（`call`/`jmp` 全库无） | `4cd0a0 mov edi,ecx` / `mov esi,[edi+0x14]` / 循环 `call 0x541d10` / `mov eax,[edi+4]` / `call 0x541d10` / `ret` | 完整析构体本身（无 `ret 4`、无 deleting 参数）；**无删除式伴生** | A |
| 8 | CUtil | `0x005230f0` | `~CUtil`（未改名） | 0 | `5230f0 jmp 0x523100`；目标 `523100 mov eax,ds:0x5705f0; mov ds:0x17adb04,eax; ret` | **待证据**：体形是全局初始化/赋值，非析构；缺 `0x5705f0/0x17adb04` 语义 | C |
| 9 | OpenSceneFile | `0x00401f40` | `~OpenSceneFile`（未改名） | 14：`0x4325495`、`0x4334608`、`0x4337100`、`0x4341461`、`0x4375421`、`0x4376558`、`0x5462285`、`0x5633462` … | `401f40 mov eax,ds:0x56a598` / `mov DWORD[eax],0x7cc178` / `ret` | **待证据**：向指针槽写 `0x7cc178`，非析构；缺该槽语义 | C |
| 10 | C3DSpark | `0x004d6960` | `~C3DSpark` | 1：`0x512d43`（其 ??_G） | `4d6960 push ebx` / `mov ebx,[0x56a58c]` / 释放 `+0x1c04/+0x1c08/+0x1c18…`；伴生 `512d40 push esi; mov esi,ecx; call 0x4d6960; test BYTE[esp+8],1; call 0x541d10; ret 4` | ??1 完整析构；伴生 ??_G=`0x00512d40` | A |

## 2. 伴生对汇总（写到各条 `source`）

| 正主 | 对端（??1 ↔ ??_G） | 证据 |
|---|---|---|
| `0x4b7310` ??_G | `0x4b7330` ??1 | 正主 `call 0x4b7330` + `operator delete` + `ret 4`；对端写 vptr `0x56f3c0` 并 `jmp` 基类 dtor `0x4b6fb0` |
| `0x4c2870` ??_G | `0x4c2890` ??1 | 正主 `call 0x4c2890` + delete + `ret 4`；对端写 3 个 vptr |
| `0x439110` ??_G | `0x439130` ??1 | 正主 `call 0x439130` + delete + `ret 4`；对端写 vptr `0x56ac20` |
| `0x438190` ??_G | `0x4381b0` ??1 | 正主 `call 0x4381b0` + delete + `ret 4`；对端零 3 个全局 + 写 vptr `0x56a9c0` |
| `0x4d6960` ??1 | `0x512d40` ??_G | 对端正主链：`call 0x4d6960` + delete + `ret 4` |
| `0x4cd0a0` ??1 | 无 | `grep -c 'call 0x4cd0a0' _disasm_cache.txt`=0、`jmp`=0；无删除式伴生 |

## 3. 验证与复跑

```
python3 tools/run_apply_export_idalib.py     # RC=0（本轮为第 2 次，含改名）
grep -rl UpdateFrame_4c8bf0 asm/pal3/decomp/ # 0：该地址无独立 decomp（thunk 未被反编译），改名的落库证据用 asm/pal3/ida_structs.json 读回
python3 pipeline/check_annotations.py        # 0 new errors + 22 frozen(advisory), 113 warnings — PASS
```

- `asm/pal3/ida_structs.json` 的 `CEffgbParticle.methods['0x004c9530'].name`=`UpdateFrame_4c8bf0`；`UIProgressBar.methods['0x00439110'].name`=`~UIProgressBar`（decomp 文件 `..._scalar_deleting_destructoruint_00439110.json` 是旧生成本，未被刷新）。
- 已刷新 decomp 的 4 条：`CEffGroupNode_~CEffGroupNodevoid_004b7310.json`、`CEffCallBack_~CEffCallBackvoid_004c2870.json`、`PalScriptProgressTimer_~PalScriptProgressTimervoid_00438190.json`、`C3DSpark_~C3DSparkvoid_004d6960.json`。

**N12 自检**：本卡改动的 10 条 `methods` 内 `grep '"name": ".*adjthunk'` = **0**（`adjthunk` 机制名只出现在 `source` 的说明文字与两条 vtable 槽名 `ProcCommonTask_adjthunk`/`Create_adjthunk`，后者不在 N12 的 methods 扫描面内）；`check` 未新增 N12/N16。

## 4. 零改动边界

- 只改 `data/annotations/structs/{CEffgbParticle,CEffSParticle,CEffGroupNode,CEffCallBack,UIProgressBar,PalScriptProgressTimer,CMeteorChain,CUtil,OpenSceneFile,C3DSpark}.json` 的方法条目（name/source/evidence_level），未改 `binary_size`/`sig_model`/成员。
- 未跑 `codegen`/`match`；`git status` 里其它 ` M` 来自并发任务（#212/#222/#236 等），不属于本卡。

## 5. 结构化字段（rev5 补）

8 条 A 级条目已同时写入结构化字段（不再只放在 source 文本里）：

| VA | role | product_of |
|---|---|---|
| `0x004c9530` | `adjustor_thunk` | `0x004c8bf0` |
| `0x004d5850` | `adjustor_thunk` | `0x004d4fc0` |
| `0x004b7310` | `scalar_deleting_dtor` | `0x004b7330` |
| `0x004c2870` | `scalar_deleting_dtor` | `0x004c2890` |
| `0x00439110` | `scalar_deleting_dtor` | `0x00439130`（slot0 未锚定，C 级缺口） |
| `0x00438190` | `scalar_deleting_dtor` | `0x004381b0` |
| `0x004cd0a0` | `complete_dtor` | 无（grep=0） |
| `0x004d6960` | `complete_dtor` | `0x00512d40`（其 ??_G） |

`name_note` 承载 `sub ecx,0xc; jmp` / `call … + operator delete + ret 4` 原文与 vtable slot0 读数；`check_annotations` 仍为 `0 new + 22 frozen — PASS`。

## 6. rev7 修正（按白砚 16:56 复核）

1. `PalScriptProgressTimer 0x00438190.product_of` 更正为 `0x004381b0`，证据 `_disasm_cache.txt:74587 438193 call 0x4381b0`。
2. `CEffSParticle.json` slot `Create_adjthunk` → `UpdateFrame_4d4fc0`；`CEffgbParticle.json` slot `ProcCommonTask_adjthunk` → `UpdateFrame_4c8bf0`（与同址 methods 同步）。
3. `CUtil 0x005230f0` / `OpenSceneFile 0x00401f40`：`flags=[]`、`role=null`、`name_note` 写非析构理由；名字取 `CUtil_5230F0` / `OpenSceneFile_401F40`（见 §8 的取舍）。
4. `C3DSpark 0x004d6960.product_of=0x512d40`：体 `push esi; mov esi,ecx; call 0x4d6960; test BYTE[esp+8],1; call 0x541d10; ret 4` 证明它是 C3DSpark 的 `??_G`；`CCBSystem::ProcCoAttack` 对同址是待更正错名，另开卡。

## 7. adjthunk 残名的全库真实口径

`grep -rn 'adjthunk' data/annotations/ | wc -l` = **200**（2026-12-01 17:08 实测，含 archive 与其它 structs）。本卡两条（`0x4c9530`/`0x4d5850`）的 `name` 与 `slots[].name` 已无 `adjthunk`，剩余命中只在 `CEffSParticle.json:315`/`CEffgbParticle.json:417` 的 `source` 叙述文本。

卡外命中（`CScreenModeNode.json` 5、`CEffShock.json` 3、`ParticleVisNode.json` 20、`WeatherEffectNode.json` 54 等）不在本卡写域，按白砚选项②处理：**本卡只清两条的 name/slots，卡外残名由「adjthunk 残名清零」单独卡承接（已建 #243）**。

## 8. CUtil / OpenSceneFile 命名取舍

HEAD incumbent 是 `~CUtil`/`~OpenSceneFile` 且 `flags:["dtor"]`；去 dtor flag 后 `~X` 会触 N18（实测 2 new），保留 `~X`+dtor 又与 lead 第4条冲突；`_todo_*` 触 N12（实测 2 new）。故取 `CUtil_5230F0`/`OpenSceneFile_401F40` 作为「非 `~X`、非占位词」的最小可过检形态，`flags=[]`、`role=null`、`name_note` 写非析构理由，`check_annotations` PASS。

## 9. name_note 调用点补证（白砚 rev9 复验）

- `CUtil 0x005230f0`：`377024: 5230f0: e9 0b 00 00 00 jmp 0x523100`；全库 `grep -n "call   0x5230f0"` = 0 ⇒ 无调用点（仅有自身定义行），无 delete/ret 4/vtable 关联。
- `OpenSceneFile 0x00401f40`：`41226: 420077 call 0x401f40`、`44670: 422410 call 0x401f40`、`45886: 422dcc call 0x401f40`（另 47283/57024/57404/400136/458615 共 8 处）⇒ 非析构、待语义取证。
- 命名：两条均用地址消歧后缀（`CUtil_005230f0`/`OpenSceneFile_00401f40`），未做语义命名；`~X` 会触 N18、`_todo_` 触 N12（实测），改名取舍已报 lead 待追认。
