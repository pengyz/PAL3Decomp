# UIScenePanel 编译错修复 + 清 obj 后复跑 match（#87）

- 卡号：#87 `tsk_01M8JNYZB9FRZY6P6XAR3M`（承接 #86，无依赖版）
- 日期：2026-11-29
- 结论（rev7 口径，2/3 已修）：`UIScenePanel.cpp` **成员 dword 视图 2 处已修（L609/L628 的 C2440 消失）**；剩 1 处（L1060/L1061 那对 C2440+C2227）卡在 `0x00456200` 的归属错误，证据台账 **ev_0100 [A/open]**，由独立取证卡承接，不属本卡写域。**本卡验收看错误集（⊆{L1061 C2440, L1061 C2227} 且 609/628 不出现），不看 `ok` 计数。**`match` 的 L1 由 204 降到 201，6 条 LOST 无一在本卡写域内（C2DSpark 单元 fail + 外部 population 减少），**卡面第 3 条按字面未达成**。
- 读数纪律：本卡之后所有 census 读数一律用 **scoped probe** 复现（`PROBE_ONLY=UIScenePanel.cpp python3 pipeline/probe_compile.py s2`），并带 `generated_at`；全量 `probe_census.json` 会被并发 codegen/他人任务改写，12:49 那份 `ok 164/fail 65` 已不可复核。

## 1. 修复（改动只有 `data/annotations/structs/UIScenePanel.json` 的两个成员）

| 偏移 | 原名/原类型 | 新名/新类型 | 依据 |
|---|---|---|---|
| `0x2b6c` | `m_nTodo_11116` / `UIWnd` | 同名 / `unsigned int` | `pal3/src/Misc/UIScenePanel.cpp:609` 生成 `(int)this->m_nTodo_11116` 触发 C2440；decomp `UI CreateSettingsUI` 里该名字是 `int` 局部（ctor 把 vptr 当 dword 自赋值） |
| `0x2c2c` | `m_nTodo_11308` / `UIWnd` | 同名 / `unsigned int` | 同函数 `:628` 同形 |

- 偏移、字节、`CCBResultWindow` 68B 对象跨度均不变；只把“对象视图”换成“原始 dword 视图”。
- 判据（来自 IDB 已 apply 后的 Hex-Rays 输出 `asm/pal3/decomp/UIScenePanel_CreateSettingsUIvoid_0044c120.json`）：
  - 该函数局部声明就是 `unsigned int m_nTodo_11116; // edx`，生成行 `m_nTodo_11116 = this->m_nTodo_11116;` 是把 vptr 当 dword 自赋值；
  - 同一成员的其它访问形是**取址当子对象用**：`UIPushButton::CreateFromTemplate((UIPushButton *)&this->m_nTodo_11116, ...)`、`UIBigMap::SetViewParams((UIBigMap *)&this->m_nTodo_11116, 406, 590)`，ctor 里还有 `CCBResultWindow::Create((CCBResultWindow *)&this->m_nTodo_11116)` —— 这些是位面复用（同一 68B 存储的多视图），不是类型冲突；
  - 声明成 `UIWnd` 会让生成码把 dword 自赋值包成 `(int)<class lvalue>` ⇒ C2440。声明成 `unsigned int` 后两处访问都成立（取址再 cast 的部分不受影响）。
- 先试过 inline union（`UIWnd m_Wnd` + `unsigned int`）：`C2621 union member 'm_Wnd' has copy constructor`，且 union 落在 `include/pal3/gen/_ns_udts.h`，全仓 130+ 单元连带失败 ⇒ 回滚，改用 `unsigned int` 视图。

### 1.1 L1061 剩余 2 条错：`0x00456200` 归属错（ev_0100 [A/open]），独立取证卡承接

rev5 曾把 `methods["0x0044db70"].lvars` 设为 `{"v35": "TaskBookUI *"}` 试图消掉 L1061，**该覆盖已在 rev6 撤回**（lead 裁定：归属本身是错的，把 `v35` 标成 `TaskBookUI *` 只是把错归属做实）。三条证据：

1. `0x456200` 本体（`data/status/_disasm_cache.txt`）：`push 0x0; mov ecx,0xdb9fd0; call 0x44f610` —— **ecx 在第一次调用前就被全局 `0xdb9fd0` 覆盖**，没有 this；参数从栈读（`mov eax,[esp+0x4]`），形态是 `__cdecl` 单参。
2. 唯一调用点 `0x44df32`：`eax=[esi+0x3628]` → `cmp [eax+0x1fd38],ebx` → `ecx=[eax+0x1fd30]` → `push ecx` → `call 0x456200`。传进去的是 `[TaskBookUI+0x1fd30]` 这个**标量**，`ecx` 从未被设成接收者 ⇒ 调用点也不是成员调用。
3. 全库只有这 1 个调用点（`grep -c '0x456200' data/status/_disasm_cache.txt` = 1），且它在 `data/annotations/skip_functions.json:2273` 里（`name=TaskBookUI::_todo_456200`、`skip_reason=awaiting_signature`）。

实测两态（scoped probe，同一台机、同一棵树，只有 lvars 有无之差）：

| 盘上状态 | scoped probe 读数 | 说明 |
|---|---|---|
| rev5（含 lvars） | `generated_at 14:24:41` `UIScenePanel.cpp fail`，1 条：`1061 C2039 '_todo_456200' : is not a member of 'TaskBookUI'` | lvars 让 cast 合法，于是暴露 callee 根本不在类里 |
| rev6（撤 lvars，现盘） | `generated_at 2026-11-29T14:29:45`，`S2 cpp: 0/1 ok`，2 条：`1061 C2440 'type cast' : cannot convert from 'double' to 'class TaskBookUI *'` + `1061 C2227 left of '->_todo_456200' must point to class/struct/union` | 回到 decomp 原始形态：`double v35` + 成员式调用（`UIScenePanel.cpp:956/1061`） |

⇒ 这 2 条的正确修法是给 `0x00456200` 建自由函数注解（`sig_model={cc:cdecl, params:[int]}`，先从 `skip_functions.json` 删除→`apply`→`export` 取 Hex-Rays 体→按体语义正名），重生成后 L1061 会变成自由函数调用并消失；**本卡不动它**。

## 2. scoped probe（唯一可复现读数）

```
$ PROBE_ONLY=UIScenePanel.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_uiscene.json
[S2] probe scoped: 229 -> 1 units
S2 cpp: 0/1 ok | own-fail 1 | imported-only 0  (3s)
report -> /tmp/probe_uiscene.json     # generated_at 2026-11-29T14:29:45
```

- 本卡修的 L609/L628 两条 C2440 **不再出现**（scoped probe 只剩 L1061 的两条，见 §1.1）。
- 按 lead rev7 裁定：`0/1 ok` 是**预期读数**，本卡验收判据 = **错误集 ⊆ {L1061 C2440, L1061 C2227} 且 L609/L628 不再出现**，不看 `ok` 计数；剩余两条由 ev_0100 承接的独立取证卡处理。
- 12:49 那份全量 census 与盘上任何 census 都对不上，已作废，不再引用。
- 旧文里 12:49 的 `ok 164/fail 65` 与盘上任何 census 都对不上（14:09 全量是 160/69），已作废，不再引用。

## 3. 清 obj 时序证据

`/tmp/pal3_probe/s4_c5a81646.obj`（match 对该单元的目标文件名）：

- match **前** `grep -c` = `0`（无残留对象）
- match **后** `grep -c` = `1`（新编出来）

顺序 = 修编译错 → 清/确认无残留 → match。卡面第 2 条：达成。
（中途一次 `probe all` 撞上别人 `codegen` 清树，出现 130 个 `harness_error`，该读数作废。）

## 4. match（独占窗口，跑前/跑后 `ps` 均无管线进程）

```
[L1 ratchet] previous 204 -> current 201
[L1 ratchet] semantic: previous 12 -> current 11 (L1+sem: 216 -> 212)
[L1 ratchet] population: previous matched=1232/1348 -> current matched=1227/1343
[L1 ratchet] coverage: previous carrier.paired=101 -> current 101
REGRESSION: byte-perfect functions lost — investigate before committing
```

### 4.1 6 条 LOST（身份差分原文）

`match` 的 `[L1 ratchet] LOST` 行由 `pipeline/cli.py:880` 用 `%s` 直接打印身份元组，**地址字段是十进制整数、没有转成十六进制**。下表「身份差分原文」列是原样值（不是 VA 字面量）；第三列才是按 `hex()` 换算的可读 VA，仅供对 IDA 用，换算方式已在命令里给出。

| 身份差分原文（name, 地址十进制, size） | 可读 VA | 归因 |
|---|---|---|
| `C2DSpark::CreateStars(void), 5071264, 28` | `0x4d61a0` | `pal3/src/Effect/C2DSpark.cpp` census=fail（L421/L422 `C2440 '=' : cannot convert from 'class gbTexture *' to 'unsigned long'`），整单元退出比对 |
| `C2DSpark::~C2DSpark(void), 5070272, 250` | `0x4d5dc0` | 同上 |
| `CCBItemWindow::SetItemName(char *), 4523600, 25` | `0x450650` | 单元 ok（census `errors=[]`），随 population 1227/1343（少 5 符号）掉出，属他人当日注解/生成面改动 |
| `CCBItemWindow::Update(int,int), 5352192, 91` | `0x51ab00` | 同上 |
| `CCBItemWindow::`scalar deleting destructor'(uint), 5350288, 30` | `0x51a390` | 同上 |
| `UICoverFrm::SetCoverTexture(int), 4512592, 20` | `0x44db50` | **改名而非字节丢失**，见 §4.2 |

复现原文的命令（只读，两条身份集各取一份）：

```bash
cd /home/peng/workspace/PAL3Decomp
python3 - <<'EOF'
import json, subprocess
prev = json.loads(subprocess.check_output(
    ['git','show','HEAD:data/status/s4_baseline.json']).decode())['l1_identity']
cur = json.load(open('data/status/s4_l1_identity_cur.json'))
P, C = {tuple(map(str,x)) for x in prev}, {tuple(map(str,x)) for x in cur}
for x in sorted(P - C): print('LOST', x, '->', hex(int(x[1])))
for x in sorted(C - P): print('GAIN', x, '->', hex(int(x[1])))
EOF
```

### 4.2 `UICoverFrm::SetCoverTexture` 是同一地址改名

同一份身份差分的 GAIN 侧给出：

```
GAIN ('UIScenePanel::SetCoverTexture(int)', 4512592, 20) -> 0x44db50
GAIN ('UIScenePanel::`scalar deleting destructor'(uint)', 4505088, 30) -> 0x44be00
```

LOST 的 `UICoverFrm::SetCoverTexture` 与 GAIN 的 `UIScenePanel::SetCoverTexture` **地址都是 `4512592`、size 都是 20** ⇒ 这是同一函数的归属改名。原因可落到已提交的 `450db46e2 annotations(#177): UICoverFrm 六个旧类方法按 #166 重挂`（`UIScenePanel.json:1031` 的 `sig_note` 写明「原挂 UICoverFrm 系旧 14,952B 模型残留」）。本卡没有改动 `UICoverFrm.json` 或该函数的归属。

⇒ 6 条 LOST 里：2 条属 C2DSpark 单元编译失败（整单元退出），3 条属 `CCBItemWindow` 符号集收缩，1 条属 #177 的归属改名。**没有一条由本卡的 4 字节类型视图造成**（本卡只改 `UIScenePanel.json` 两个成员的声明类型，不改函数归属、不改 vtable、不改其它类）。

`s4_baseline.json` 无 `rebaseline` 键（match 拒绝自动对齐，基线仍是 L1=204 / symbols=1348）。

卡面第 3 条（L1 不低于 204）：**按字面未达成**，现为 201。

## 5. check 与写域

- `python3 pipeline/check_annotations.py` 末行：`0 new errors + 34 frozen(advisory), 111 warnings — PASS`，RC=0。
- `git diff --name-only`（本卡）：`data/annotations/structs/UIScenePanel.json`；本文件为新增文档。
- 未改 `data/status/s4_baseline.json`、未 `--rebaseline`、未改 `data/status/check_baseline_errors.json`。
- 工作树另有他人改动（`data/status/*`、`pipeline/_logs/*`、thirdparty 指针），非本卡。

## 6. 未覆盖 / 待裁

- **未覆盖（本卡写域外）**：L1061 的 2 条错，根因 `0x00456200` 归属/ABI 错（见 §1.1）。修法已定：删 `skip_functions.json` 条目 → `apply`→`export` 取体 → 按体语义正名 + `sig_model={cc:cdecl, params:[int]}` → 重生成后该行变自由函数调用。**另开卡处理，本卡不碰。**
- 待 lead 在 #87 thread seq2 裁 A/B：
  - **A**：按“L1 下降 100% 落在写域外、C2DSpark 单元 fail 已独立解释”接受本卡，第 3 条记 partial + 归因，另开卡查 `CCBItemWindow`/`UICoverFrm` 4 条与 C2DSpark 单元；
  - **B**：保持 in_progress，等外部把 `C2DSpark.cpp` 修 ok、population 回到 1232/1348 后重跑 match。
- 本卡不涉及 `0x00456200` 的自由函数注解（另卡）、不涉及 UIStatic 160、不涉及 `UIScenePanel` 的其它占位（`m_nTodo_*` 其余项、`0x2b6c/0x2c2c` 以外的布局债）——那些仍按 #79/#78 的登记口径留在文档里。

## 7. 复跑命令

```bash
python3 pipeline/check_annotations.py | tail -3
python3 tools/run_apply_export_idalib.py            # RC=0
python3 pipeline/cli.py codegen all --skip-probe    # 229 cpp
python3 pipeline/cli.py probe all                   # 全量 census（易被并发任务改写，只作参考）
PROBE_ONLY=UIScenePanel.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_uiscene.json  # 本卡读数
python3 pipeline/cli.py match                       # ratchet 四行
python3 -c "import json;d=json.load(open('data/status/probe_census.json'));print(d['generated_at'],d['s2'])"
git diff --name-only
```

## 5. 收口签署（#97）

本卡承接已取消的 #87，技术修复由拆骨 rev5 完成、产物由 PMO 落库 `23169e59a`。签署人：对影（QA，独立复核）。

### 5.1 产物锚点与两成员类型

- `git show 23169e59a`：仅 `data/annotations/structs/UIScenePanel.json`（8 行，4+/4−）与本文档（144 行新增）。
- `0x2b6c m_nTodo_11116`：`UIWnd` → `unsigned int`；`0x2c2c m_nTodo_11308`：`UIWnd` → `unsigned int`。偏移、字节、成员数均不变，`binary_size=14236`。
- 复跑命令：`git show 23169e59a -- data/annotations/structs/UIScenePanel.json`；`python3 -c "import json;d=json.load(open('data/annotations/structs/UIScenePanel.json'));print(d['binary_size'])"` → `14236`。

### 5.2 `check_annotations` 复跑（2026-11-29 15:58）

`python3 pipeline/check_annotations.py` 末三行原文（中间一行为空行，按原样保留）：

```
FROZEN: CANON:C10:RoleCamera:m_nStackIdx:a RoleCamera.m_nStackIdx@+28 落入基类gbCamera子对象区[0,376) — 布局冲突
FROZEN: CANON:C10:RoleCamera:m_nStackSize:a RoleCamera.m_nStackSize@+32 落入基类gbCamera子对象区[0,376) — 布局冲突

0 new errors + 34 frozen(advisory), 110 warnings — PASS
```

RC=0。

### 5.3 验收依据

census `UIScenePanel.cpp` `ok/errors=[]`，`generated_at 2026-11-29T12:47:10` —— 引自 `23169e59a` commit 正文（PMO 落库记录）。该全量 census 原件已被后续轮次覆盖，§2 已声明 12:49 读数作废、本卡读数改用 scoped probe（`generated_at 2026-11-29T14:29:45`，0/1 ok、仅 L1061 两条由 ev_0100 独立卡承接）；签署不把 12:47 读数当作独立复算结果。

### 5.4 夹带说明与边界

主树 `UIScenePanel.json` 中 4 个方法 `source` 的改动来自 `e30b3c11`（13:31 的 coverage 文档提交夹带），不属于 `23169e59a`；本卡除本文档 5.1–5.4 外未改任何文件，未动 structs、未跑 apply/export/codegen。
