# 命名落地的字节影响对账（#144 Top5 + #147 批次2）

范围：只读对账。本文不跑 apply/export/codegen/probe/match，不修改 `data/annotations/structs/` 与 `pal3/src/`。
读数时点：2026-11-30 02:40–02:45（`probe_census.json` generated_at=2026-11-30T01:50:13；`s4_baseline.json` mtime=01:57；`/tmp/c144_match2.log` 为 #144 落地尝试后的 match 现场）。

## 0. 结论先行

| 批次 | 落地成员数 | 生成行变化 | match 前后 |
|---|---|---|---|
| #144 Top5 | **0**（实验后整批回退） | 实验期 1 条（`0x64` 指针成员），回退后注解恢复原名 | 204→187，但成因是 codegen headers 枚举 include 缺陷，不是命名 |
| #147 批次2 | **0**（#143 本身判定「可进批次 0」） | 0 | 未产生新读数 |

因此本卡能给的硬结论是：**这两批都没有「命名落地改变生成码」的样本**；`#144` 唯一一次生成行变化来自实验期临时注解，且随后被回退，不能算落地收益。

## 1. #144 Top5：注解层已回退，生成树仍留实验痕迹

### 1.1 注解现状（命令可复跑）

```
python3 - <<'EOF'
import json
for cls,offs in [("UI3DModelNode",["0x64","0x68"]),("RoleStatePanel",["0x1120","0x25b94"]),("UITitle_ArcSave",["0x80","0x118"])]:
    d=json.load(open(f"data/annotations/structs/{cls}.json")); km=d.get("known_members",{})
    print(cls, {o:(km.get(o) or {}).get("name") for o in offs})
EOF
```

输出：

```
UI3DModelNode {'0x64': 'm_nTodo_064', '0x68': 'm_nTodo_068'}
RoleStatePanel {'0x1120': 'm_unk_0x1120', '0x25b94': 'm_unk_0x25b94'}
UITitle_ArcSave {'0x80': 'm_unk_0x80', '0x118': 'm_unk_0x118'}
```

⇒ Top5 的五个候选**一个都不在库里**，与 #144 提交说明「整批回退」一致。

### 1.2 生成树残留（关键发现）

`pal3/src/Misc/UI3DModelNode.h`（mtime 11-30 01:39，实验期生成）第 15 行仍是：

```cpp
    gbRenderEffect * m_pAdditiveBlend; // +0x64
```

`pal3/src/Misc/UI3DModelNode.cpp`（mtime 01:41）构造器第 25 行：

```cpp
  this->m_pAdditiveBlend = ((gbRenderEffect *)0);
```

同构造器第 23 行是未命名成员的形态，可作对照：

```cpp
  this->m_nTodo_0E8 = 0;
```

⇒ 命名确实改变生成行**标识符**（`m_pAdditiveBlend` 取代 `m_nTodo_064` 形式的成员名），但操作数形态与类型转换由成员**类型**决定，不由名字决定；这一条本身就是「改名不改字节」的直接旁证。

⚠️ 同时说明当前树与注解**不一致**：注解已回退为 `m_nTodo_064`，而 `pal3/src` 仍是实验期产物。下一批任何 `codegen` 都会以注解为准重生成，这属于「待重生成」状态，不是本卡改动。

### 1.3 #144 的 match 现场（/tmp/c144_match2.log:196-199）

```
[L1 ratchet] previous 204 -> current 187
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 216 -> 199)
[L1 ratchet] population: previous matched=1232/1348 -> current matched=1158/1271
[L1 ratchet] coverage: previous carrier.paired=101 -> current 94
```

日志 `:201` 写「丢失函数 **19** 个(身份差分)」，但 `:203-214` 只打印前 12 条就以 `... 共 19` 截断——只看日志会漏 7 条。完整 19 条由两份身份表逐 VA 差集得到（`data/status/s4_baseline.json` 的 `l1_identity` 204 条 vs `data/status/s4_l1_identity_cur.json` 187 条，后者 mtime 01:57 与本次 ratchet 同批）：

| # | VA | 函数 | size |
|---|---|---|---|
| 1 | 0x4431B0 | CCBPanelSlot::`scalar deleting destructor'(uint) | 30 |
| 2 | 0x443CA0 | UISceneMap::ProcessSceneChange(float) | 54 |
| 3 | 0x444AA0 | CCBResultWindow::`scalar deleting destructor'(uint) | 30 |
| 4 | 0x444AC0 | CCBResultWindow::~CCBResultWindow(void) | 11 |
| 5 | 0x444D20 | CCBResultWindow::SetDirty(void) | 8 |
| 6 | 0x4461D0 | CCBUIPanel::`scalar deleting destructor'(uint) | 30 |
| 7 | 0x449980 | CCBUIPanel::SetUserData(int) | 13 |
| 8 | 0x449B90 | CCBUIPanel::FocusCurrentRole(void) | 66 |
| 9 | 0x44DB50 | UICoverFrm::SetCoverTexture(int) | 20 |
| 10 | 0x450070 | UISceneMap::`scalar deleting destructor'(uint) | 30 |
| 11 | 0x452830 | UIAnimateCtrlEX::`scalar deleting destructor'(uint) | 30 |
| 12 | 0x456220 | TaskBookUI::Reset(void) | 84 |
| 13 | 0x4B0520 | UITitle_JDHY::`scalar deleting destructor'(uint) | 30 |
| 14 | 0x4B2C70 | UITitle_JDHY::Render(void) | 173 |
| 15 | 0x523E60 | UISceneMap::GetSceneInfo(void) | 12 |
| 16 | 0x52FBA0 | UISceneMap::SetCurrentMapID(int) | 13 |
| 17 | 0x530990 | UIAnimateCtrlEX::SetTextBottom(int) | 13 |
| 18 | 0x535960 | UISceneMap::SetColorIfValid(int) | 14 |
| 19 | 0x535E50 | UISceneMap::SetFieldIfValid(int) | 17 |

同时新增 L1 2 个（GAIN）：

| VA | 函数 | size |
|---|---|---|
| 0x44BE00 | UIScenePanel::`scalar deleting destructor'(uint) | 30 |
| 0x451D80 | UITitle_BBTY::`scalar deleting destructor'(uint) | 30 |

`19 − 2 = 17` 是 204→187 的净差；上一版把它写成「17 条 LOST」是错的，此处更正。

归因不变：这 19 条与 #144 Top5（`UI3DModelNode/RoleStatePanel/UITitle_ArcSave`）无交集，集中在 `UISceneMap/CCB*/UITitle_JDHY/UIAnimateCtrlEX`，与同批 `codegen headers` 枚举 include 缺陷（`probe_census.json` generated_at 2026-11-30T01:50:13，229/ok159）同时发生；日志 `:216-217` 亦写「baseline+detail pair restored to previous run」「REGRESSION: byte-perfect functions lost」，说明 ratchet 没有自动对齐。

复跑命令：

```
python3 -c "import json;cur={r[1]:r for r in json.load(open('data/status/s4_l1_identity_cur.json'))};base={r[1]:r for r in json.load(open('data/status/s4_baseline.json'))['l1_identity']};print('LOST',len(set(base)-set(cur)),'GAIN',len(set(cur)-set(base)))"
```

## 2. #147 批次2：零落地，无生成行可对比

#143 取证包自身结论（sha256=b6e7f390…）：可进批次 0、需补探针 17、不进批次 3。且 7 条 `UIFrameContainer` 成员的**类型早已在注解里**（现名 `m_unk_0x1120` 等），缺的只是语义；`0x25b94` 全库仅 3 条指令（`0x48496b` 写、`0x4a1ffa call 0x4422e0`、`0x4a2537 call 0x442390`），无模板字符串绑定。

⇒ 本批既没有「类型变化」也没有「名字变化」，生成行对比为空；`pal3/src` 中这些成员仍以 `m_unk_0x…`/偏移访问出现，属预期。

## 3. 为什么「改名不改字节」应作为预期而非意外

- 成员名不进二进制；MSVC 的成员访问按偏移编译，名字只影响调试信息（本工程不产 PDB 参与比对）。
- 真正影响字节的是：成员类型（宽度/符号/指针）、结构体尺寸、成员顺序/偏移、以及由类型派生的取址与转换形态。
- 因此命名批次的价值在**可读性与后续标注质量**，不在 L1；若某批出现 L1 变化，应优先怀疑该批同时改了类型/偏移/生成器，而不是名字本身。

## 4. 下一批（批次3）该不该扩：可观测指标与阈值

前置条件（全部满足才考虑扩批）：

1. `probe_census.json` 的 `s2.ok ≥ 165`（恢复 #144 之前的基线；当前 159/229）；
2. `codegen headers` 枚举 include 缺陷已修（`UIButton.h`/`UIStaticFlex.h` 的 `UIButton_UIBUTTON_STATE`、`UIStaticFlex_State` 未声明），229 单元编译错回落到基线；
3. 单跑 `match` 的 population 回到 `matched≥1232/1348`，无 rebaseline。

扩批判据（满足其一即可扩，否则维持小批）：

| 指标 | 阈值 | 采集方式 |
|---|---|---|
| 生成行替换率 | 本批落地成员中 **≥80%** 在 `pal3/src` 出现 `this->新名`（其余单列原因） | `grep -c "this->m_Xxx" pal3/src/**` 逐条 |
| L1 变异 | 与本批相关的 L1 变化必须为 **0**；出现 ≠0 即视为混入类型/偏移改动，停批 | 单跑 `match` 的 ratchet 四行 |
| population | 前后 `matched` 不缩、`symbols` 不缩 | 同上 |
| 单批规模 | 前置条件未满足时 **≤5 条/批**；满足后可到 **20 条/批** | 批次卡面 |

## 5. 只读声明与复跑命令

- `git status --porcelain data/annotations/structs` → 仅 `M data/annotations/structs/UIButton.json`（#123 遗留，非本卡）；
- `git status --porcelain pal3/src` → 空（生成物未跟踪）；
- 本卡未运行 apply/export/codegen/probe/match，全部读数来自既有文件与 `/tmp/c144_match2.log`；
- 复跑对账：`python3` 片段见 §1.1；`grep -n "m_pAdditiveBlend" pal3/src/Misc/UI3DModelNode.*`；`grep -n "L1 ratchet" /tmp/c144_match2.log`。
