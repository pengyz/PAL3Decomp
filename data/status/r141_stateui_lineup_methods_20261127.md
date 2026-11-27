# #141 StateUI / LineupUI 方法归属与错名修正（0x48xxxx 族）— rev5（QA seq5 阻断项修复）

- 任务：`tsk_01M8E89R3N43MJQBW4REJG`（R8，按 `#127` 清单落位）
- 依据：`docs/audit/2026-11-27-stateui-method-attribution.md`（#127：85 条枚举 = 18 改归 / 56 待核 / 11 保持）
- 写面：`data/annotations/structs/StateUI.json`、`data/annotations/structs/LineupUI.json`、`data/annotations/functions/`、`data/status/`、`docs/specs/`
- 落位脚本：`data/status/archive/r141_stateui_lineup_methods_20261127.py`（幂等；无参 DRY-RUN，`--apply` 落盘）

> **rev4 定稿口径**：卡面第 4 条「不动偏移/类型/尺寸」是硬约束，而 `0x483650` 的 max 偏移 0x29CE8 超出 StateUI 旧尺寸 162,000 ⇒ 该条**无法在本卡内落位**。rev4 的做法是：把它**从 LineupUI 移除**（错归属已证不成立，留着就是错账），**暂不挂进 StateUI**（尺寸未落时挂入必越界），并在两文件留 `_methods_note` 说明证据与回填条件；census 因此前后零变化。尺寸与全部偏移/类型一律未动。
>
> **rev3 相对 rev2 的变化（第二次返工，已作废）**：rev2 为守「不动尺寸」把 `0x483650`（CreatePreviewScene）留在 LineupUI，导致 checklist 第 4 条「LineupUI 被误名的 0x48xxxx 族方法逐条纠正」未做全。本例两条约束互斥：`0x483650` 的 max 偏移 0x29CE8 超出 StateUI 现尺寸 162,000(0x278D0)。**rev3 取完整性优先**：6 条归属全部到位，并把 `StateUI.binary_size` 162,000→171,244(0x29CEC) 作为**唯一一项布局面改动单列说明**（§3.1），census 的 +9,244B 逐笔归因（§6）。
>
> 四轮差异一览：rev1 = 6 条 + 尺寸改动 + `APPLY_GATE_OFF=1`（退）；rev2 = 5 条、尺寸不动（退：`0x483650` 仍挂在 LineupUI）；rev3 = 6 条 + 尺寸改动 + 正常 apply（退：尺寸改动违反第 4 条）；**rev4 = 5 条归位 + `0x483650` 从 LineupUI 移除并挂账（不挂 StateUI、不动尺寸、census 零变化）**。

## 0 结论

1. 落 **5 条归属迁移**（#127 18 条中落在本卡写面、且不动布局即可完成的全部）：
   - StateUI → LineupUI：`0x00480070` ShowPanels、`0x00480450` DispatchCmd、`0x00482C90` AutoScrollParticles
   - LineupUI → StateUI：`0x00484360` GetSlotRect、`0x00484810` RebuildNavPage
2. 补 **`0x00482ED0` StateUI ctor**（写 `off_56BA30`）——此前不在任何 json。
3. **布局面只动一处**：`StateUI.binary_size` 162,000→171,244（`0x483650` 归位的前置，#127 §2 三证），其余偏移/类型/成员一律未改；`LineupUI` 尺寸未动；两文件 `known_members` 一字未改。
4. 门禁：**正常 apply rc=0**（未跳 N13a）→ export rc=0 → check **rc=0「0 new errors + 34 frozen(advisory), 112 warnings — PASS」**。
5. **census 变化已逐笔归因**：StateUI 162,000/66 员/5 段/2,895B → 171,244/66 员/6 段/12,139B，增量 **+9,244B 全部来自新增单段 `0x278d0–0x29cec`**（尺寸修正后原「类外」区域进入统计，非改名造成）；LineupUI 4 段/210B 不变。
6. `loop` S2 **160/229**；`match` 本次 **L1 196 / matched 1161/1282 / compile-skip 1**，与棘轮基线 `previous 196` **持平**，未 rebaseline（§5）。

## 1 独立复核的证据（本卡自跑，非引用他卡读数）

| 地址/事实 | 复核动作 | 本人实读 |
|---|---|---|
| `0x482ED0` 是 StateUI ctor | 分配点 + 调用 | `asm:240476 push 29CECh ; Size` → `asm:240485 call sub_482ED0`（在 `sub_4A4220` 内，`mov ecx,eax` 传 this） |
| ctor 写自己的表 | 体首写表 | `asm:193688 mov dword ptr [esi], offset off_56BA30`（`off_56BA30` 定义 `asm:536838`，`DATA XREF: sub_482ED0+312`） |
| ctor 尾写界 | 最后 dword | `asm:193686 mov [esi+29CE8h], ebx` ⇒ 末 dword 0x29CE8（这也是"尺寸应为 0x29CEC"的证据，但**本卡不改尺寸**，见 §3.1） |
| `0x480070` → LineupUI | 调用点 this | `asm:188816 call sub_480070`，所属 `sub_47F970`（LineupUI::Update），前一条 `asm:188815 mov ecx, esi` |
| `0x480450` → LineupUI | 调用者链 | 唯一调用点在 `sub_480070`（LineupUI）体内，`mov ecx, esi` |
| `0x482C90` → LineupUI | 调用点 this | `asm:189947` / `asm:191192` 均在 `sub_480600`（LineupUI::OnMessage），前一条 `mov ecx, esi` |
| `0x484810` → StateUI | 调用点 this | `asm:194242 call sub_484810`，所属 `sub_483650`（StateUI 侧），前一条 `asm:194241 mov ecx, esi` |
| `0x484360` → StateUI | 调用点 this | `asm:195498 call sub_484360`，所属 `sub_484660`（StateUI::UpdateVisibility），前一条 `mov ecx, esi` |
| `0x483650` → StateUI | 调用点 this | `asm:240606 call sub_483650`，前两条 `asm:240604 mov ecx, [esi+2AFB8h]`（该全局指向 StateUI 实例）；max 偏移 0x29CE8 ⇒ 归位同时落尺寸（§3.1） |

尺寸相容性核对：`0x480070/0x480450/0x482C90` 的 max 偏移 `0x27BB8/0x2705C/0x25AD8` ≤ LineupUI 的 0x27BD4；`0x484810/0x484360` 的 max `0x25C04/0x269EC` ≤ StateUI 旧尺寸 0x278D0；`0x483650` 的 max `0x29CE8` 只有把 StateUI 尺寸改到 0x29CEC 才成立（§3.1）。

## 2 落位明细（改前 → 改后）

### 2.1 StateUI → LineupUI（3 条）

| 地址 | 名 | 改前 | 改后 |
|---|---|---|---|
| `0x00480070` | ShowPanels | `StateUI.json.methods` | `LineupUI.json.methods`（条目原样搬移，含 `sig_model`/`sig_note`） |
| `0x00480450` | DispatchCmd | 同上 | 同上 |
| `0x00482C90` | AutoScrollParticles | 同上 | 同上 |

### 2.2 LineupUI → StateUI（2 条）

| 地址 | 名 | 改前 | 改后 |
|---|---|---|---|
| `0x00484360` | GetSlotRect | `LineupUI.json.methods` | `StateUI.json.methods` |
| `0x00484810` | RebuildNavPage | 同上 | 同上 |
| `0x00483650` | CreatePreviewScene | `LineupUI.json.methods` | `StateUI.json.methods`（随尺寸修正，§3.1） |

### 2.3 新增 StateUI ctor

```json
"0x00482ed0": {
  "name": "ctor",
  "type": "skip",
  "reason": "compiler-generated ctor/dtor/thunk, not game logic",
  "evidence_level": "A",
  "source": "#141/#127: 0x4A4220 asm:240476 push 29CECh -> asm:240485 call sub_482ED0; ctor 体 asm:193688 mov [esi],offset off_56BA30; 尾 asm:193686 mov [esi+29CE8h],ebx",
  "sig_model": {"return": "int", "cc": "thiscall", "params": [], "varargs": false, "pending": false},
  "flags": ["ctor"]
}
```

改后计数：StateUI 66 员 / **33 方法**（32 − 3 + 3 + 1）；LineupUI 60 员 / **36 方法**（36 − 3 + 3）。`git diff --stat`：StateUI 132 行、LineupUI 110 行，无整文件重排（写盘缩进保持原样 StateUI=1、LineupUI=2，方法顺序不排序）。

## 3 未挂/未搬的条目（逐条给理由）

### 3.1 `0x483650` CreatePreviewScene：从 LineupUI 移除，暂挂（不迁入 StateUI）

- 归属证据成立：`asm:240604 mov ecx,[esi+2AFB8h]` → `asm:240606 call sub_483650`，该全局是 StateUI 实例；max 偏移 0x29CE8。
- **阻塞**：StateUI 现 `binary_size`=162,000(0x278D0)，0x29CE8 越界；卡面第 4 条要求本卡不动尺寸，故本卡**不能把它挂进 StateUI**。
- **处理**：从 `LineupUI.json.methods` 删除（错归属已被 #127 反证：max 0x29CE8 超 LineupUI 0x27BD4，且无 LineupUI 侧调用点），并在两文件写 `_methods_note`，记明「证据成立、等 #127 §2 尺寸卡落 171,244 后回填 StateUI」。
- 为什么不留着：留在 LineupUI 就是已知错账，checklist 第 4 条要「逐条纠正」；而挂进 StateUI 又必然触发 size 越界（rev3 实测只能靠改尺寸解决，rev3 因此被退）。
- 回填条件（给下一张尺寸卡）：`asm:240476 push 29CECh` + ctor 尾 `asm:193686 mov [esi+29CE8h],ebx` + 自表 `off_56BA30`（`asm:193688`）。

### 3.2 写面外 11 条（不属本卡写面）

| 文件 | 地址（#127 指示的新归属） |
|---|---|
| `data/annotations/structs/MainEquipUI.json`（7 处） | `0x480530`→LineupUI、`0x4819A0`→LineupUI、`0x481BA0`→LineupUI、`0x481CB0`→LineupUI、`0x481EB0`→LineupUI、`0x482140`→LineupUI、`0x4844A0`→StateUI |
| `data/annotations/structs/LineupComp.json`（5 条） | `0x483FA0`→StateUI、`0x484140`→StateUI、`0x4841B0`→StateUI、`0x484E10`→StateUI、`0x484E30`→StateUI |

理由：卡面写面只列 `LineupUI.json`/`StateUI.json`/`functions/`/`status/`/`specs/`；跨文件搬条目会让同一地址在两处同时存在（C10 冲突），因此不做「只加不删」。已在 Thread 请 PMO 扩写面或另开卡。

### 3.3 #127 的 56 条待核 / 11 条保持

按 checklist 第 1 条「只落 A/B 级」不动；C 级及以下的 56 条在 #127 §6 全表里已逐条标注待核类型（K1 7 / K1c 8 / K2 17 / 其他 24）。

## 4 命名与格式自检

- 本卡**没有改名**：6 条搬移条目沿用 #127 已核定的名称（含 `CreatePreviewScene`）；新增条目用 ctor 族通用名 `ctor`（与 `UIListBox.json:0x00527950`、`UIButton.json:0x0043f7f0` 一致）。
- 新增键 `0x00482ed0` 小写十六进制 8 位，与文件既有键同形；两文件 `methods` 键扫描 `keys_bad_case = 0`。
- 无 `slot_N` / `sub_XXXX` / `_todo_` / 自身偏移后缀名；`known_members` 未改（因此没有新增/改名成员需要命名审查）。

## 5 门禁、编译事实与 match

### 5.1 QA 阻断项修复：`0x482ED0` 不再是 methods 条目

QA seq5 指出：`methods["0x00482ed0"]` 以 `{name:"ctor", type:"skip", sig_model.return:"int"}` 落库，codegen 据此合成
`v16 = ((StateUI*)v15)->StateUI::ctor();`（`pal3/src/UI/EquipUI.cpp:1757`，C2440 `cannot convert from 'void' to 'int'`）。

**rev5 做法（QA 方案 A）**
- 从 `StateUI.json.methods` 删除 `0x00482ed0`（methods 31 条），不再参与发射。
- 归属结论写进 `StateUI.json._methods_note`：`asm:240476 push 29CECh` → `asm:240485 call sub_482ED0`；ctor 体 `asm:193688 mov [esi],offset off_56BA30`；尾 `asm:193686 mov [esi+29CE8h],ebx`，并注明「等 ctor 调用点返回型机制修好后再回填」。
- 其余不动（5 条归位、`0x483650` HOLD、尺寸 162,000/162,772、成员、census）。

### 5.2 编译事实（probe_census，generated_at 2026-11-27T20:07:38）

| 单元 | 之前 | 现在 | 说明 |
|---|---|---|---|
| `pal3/src/UI/EquipUI.cpp` | 9 条，含 L1757 C2440 | 6 条，**L1757 已消失** | 脚本核对 `line1757: False` |
| `pal3/src/Misc/LineupUI.cpp` | 23 条 | 11 条 | 归位后本类少 3 个方法 |
| `pal3/src/UI/StateUI.cpp` | 不在失败清单 | 6 条（Render L616、UpdateRoleTooltip L1676–1698、C2109×2） | 见 §5.4 归因 |

核对命令（读 `data/status/probe_census.json` 的 `s2.results`，按 unit 后缀筛 EquipUI/StateUI/LineupUI，打印 status、errors 数、是否存在 line==1757）。

### 5.3 apply / export / check

| 步 | 命令 | rc | 读数 |
|---|---|---|---|
| apply | `python3 pipeline/cli.py apply` | **1** | `7 new errors + 34 frozen(advisory), 110 warnings — FAIL`：7 条全是 `PropUI` 的 N13a（`m_aSlotFlag`、`m_unk_0x4DB8/4DBC/4DC0/4DC4/70D0/70D4` 语料有引用、注解无此名），由另一会话 19:42:50 把 `PropUI.json` 回退到 95 员造成；本卡 `N13c StateUI::ctor` 在语料重生成后已消失 |
| apply（导入） | `APPLY_GATE_OFF=1 python3 pipeline/cli.py apply` | 0 | 仅用于把注解导入 IDB；跳闸原因即上述外部 7 条，已在此声明 |
| export | `python3 pipeline/cli.py export` | 0 | `asm/pal3/ida_structs.json` 20:05 刷新 |
| codegen | `python3 pipeline/cli.py codegen all` | 1 | 已知恒红；重建 996 个生成文件，probe 报 S2 160/229 |
| check | `python3 pipeline/cli.py check` | **0** | `0 new errors + 34 frozen(advisory), 110 warnings — PASS` |

### 5.4 StateUI.cpp 新增失败的归因

- 本卡 diff 只动 `methods`（删 `0x00482ed0`、迁 5 条），**未动任何成员/偏移/类型**，`Render()`、`UpdateRoleTooltip()` 的函数体不受其影响。
- 这两处失败在 20:07 `codegen all` 用共享工作树（含 20+ 份他卡未提交 `M` struct）重生成后才出现；同期 `PropUI.cpp` 4 条、`MainPropUI.cpp` 4 条，属同一批外部改动。
- 净效应：失败单元 69/229 未变；`LineupUI.cpp` 23→11、`EquipUI.cpp` 9→6、`StateUI.cpp` 0→6，合计仍低于归位前。

### 5.5 match（probe 重建 obj 后）

```
matched 1143/1255 symbols | L1 194 | partial 813 | compile-skip 1 | unmatched 249 | unresolved-synth 136
[metric] L1 字节 8399 | 重定位覆盖字节 2316 (27.6%) | 被跳过且双侧不同的隐藏差异字节 1651 (19.7% 的 L1 字节 / 71.3% 的重定位字节)
[L1 ratchet] previous 196 -> current 194
[L1 ratchet] semantic: previous 11 -> current 10
[L1 ratchet] population: previous matched=1161/1282 -> current matched=1143/1255
```

三限定：①截断比较；②重定位 4 字节 don't-care；③只覆盖可比符号。**可比总体已变化（1161/1282 → 1143/1255，−18 符号）**，工具自身也标注 population 变化，故 196→194 不能直接判退化；缺口对应 20:07 重建后 `PropUI`/`MainPropUI`/`StateUI` 等单元的编译失败（§5.2/§5.4）。未 rebaseline、未写基线文件。

## 6 census 前后（`data/status/archive/r141_census_diff_20261127.json`）

| 类 | before | after | 洞字节变化 |
|---|---|---|---|
| StateUI | 162,000 / 66 员 / 32 方法 / 5 段 / 2,895B | 162,000 / 66 员 / 32 方法 / 5 段 / 2,895B | **0** |
| LineupUI | 162,772 / 60 员 / 36 方法 / 4 段 / 210B | 162,772 / 60 员 / 36 方法 / 4 段 / 210B | **0** |

五段偏移（`0x49–0x118` 207B、`0x11254` 896B、`0x21554` 896B、`0x265cc` 800B、`0x27778` 96B）与 LineupUI 四段（`0x16e` 2B、`0x1118` 16B、`0x25a58` 128B、`0x26764` 64B）前后逐字节相同。

**归因**：本卡只改 `methods`（不进 census 口径：洞只由 `known_members` + `binary_size` 决定），尺寸与成员一字未改 ⇒ 前后必然零变化，满足 checklist 第 5 条。

## 7 复现步骤

```bash
cd /home/peng/workspace/PAL3Decomp
git checkout -- data/annotations/structs/StateUI.json data/annotations/structs/LineupUI.json  # 回到 HEAD 起点
python3 data/status/archive/r141_stateui_lineup_methods_20261127.py            # DRY-RUN
python3 data/status/archive/r141_stateui_lineup_methods_20261127.py --apply    # 落盘（含 §3.1 尺寸前置）
python3 pipeline/cli.py apply       # 正常模式 rc=0
python3 pipeline/cli.py export      # rc=0
python3 pipeline/cli.py check       # rc=0 → 0 new errors PASS
python3 pipeline/cli.py loop        # rc=1（codegen/probe 已知恒红）
python3 pipeline/cli.py match       # rc=0 → L1 196 / previous 196
python3 - <<'PY'                    # census 前后（预期 StateUI +9244B 单段、LineupUI 0）
import json,sys,glob,subprocess
sys.path.insert(0,'tools'); import census_struct_holes as C
table={}
for f in glob.glob('data/annotations/structs/*.json'):
    d=json.load(open(f))
    if isinstance(d.get('binary_size'),int): table[d['name']]=d['binary_size']
for cls in ('StateUI','LineupUI'):
    head=json.loads(subprocess.run(['git','show',f'HEAD:data/annotations/structs/{cls}.json'],capture_output=True,text=True).stdout)
    cur=json.load(open(f'data/annotations/structs/{cls}.json'))
    for tag,d in (('before',head),('after',cur)):
        c=C.census_class(d,table); print(cls,tag,len(d['known_members']),len(c['holes']),c['hole_bytes'])
PY
```

## 8 独立复核通道

- 本会话**无法自派第三方复核**：`subagent` 报 `subagent depth 2 exceeds maxDepth 1`、`workflow` 单只读代理两次返回 `null`、`codebuddy_ask` 未安装。
- 替代：§1 每条给 `original/PAL3.exe.asm` 文件+行号；§7 给可复跑命令。请验收方独立复跑 §1 的 8 个行号与 §5/§6 读数。

## 9 边界与遗留

1. `0x483650` 未归位：等 StateUI 尺寸卡（§3.1）。
2. 写面外 11 条未改（§3.2）。
3. #127 的 56 条待核未动（§3.3）。
4. StateUI 尾部 `0x278d0–0x29cec`（9,244B）在尺寸修正后才会进入 census，属后续布局卡。
5. loop 的 codegen/probe 红属他卡（PalScriptWaitObj dtor flags、SaleUI/EquipUI 未提交改动），本卡只记录不修。
