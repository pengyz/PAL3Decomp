# 命名批次1（Top5）落地尝试与整批回退（#144）

- 日期：2026-12-01；任务：#144；执行包来源：`docs/audit/2026-12-01-naming-batch1-plan.md`（#141，N=1）。
- 结论：**落地失败，已整批回退到批前 sha**。失败原因不是该条命名本身，而是门禁用的生成树在我执行 `codegen headers` 后整体劣化（单元 229→0 ok，临时补两处 include 后 159 ok，基线 165），match 因此 L1 204→187、population 1232/1348→1158/1271。
- 本文件记录：批前状态、diff、五道门读数、回退证据、生成树副作用与后续建议。

## §1 批前状态（2026-12-01 01:36）

```
$ git status --porcelain data/annotations/structs
 M data/annotations/structs/UIButton.json        # #123 已验收、待 Project owner 提交的遗留
$ sha256sum data/annotations/structs/UI3DModelNode.json
813a4d53fa4af5e33fd9e10b891941bab6debd14cafff156d977f8225c69f20e  UI3DModelNode.json
$ ps -ef | grep -E "cli.py|compare_pal3|probe_compile|codegen|apply_export" | grep -v grep
（无输出）
```

#141 执行包 Top5 最终口径：**N=1**，唯一入选 `UI3DModelNode::0x64` → `m_pAdditiveBlend`（`int` → `gbRenderEffect *`，4B 不变）；其余 4 条停在 A 级判据，按“不凑满 5 条”不落地。

## §2 应用的 diff（仅 1 文件 5 处字段）

`data/annotations/structs/UI3DModelNode.json` 的 `known_members["0x64"]`：

- 旧：`m_nTodo_064` / `int` / `source:"binary: ctor sets to 0; *(this+25)"` / `evidence_level:"unverified"`
- 新：`m_pAdditiveBlend` / `gbRenderEffect *` / `source:"A:NewRenderEffect store asm:268186-268189 push \"gfxscript\\AdditiveBlend.gbf\"+call gbEffectMgr::NewRenderEffect+mov [ebx+64h],eax; used as pEffect in decomp ..._Rendervoid_004b7650.json L94/141 and ..._RenderActorTransform2void_004b7590.json L21"` / `evidence_level:"A"` / `name_note:"效果文件字面量 AdditiveBlend.gbf + 与 C3DSpark.m_pAdditiveBlend 同型；无第二语义候选"`

```
$ git diff --stat data/annotations/structs/UI3DModelNode.json
 1 file changed, 5 insertions(+), 4 deletions(-)
$ sha256sum  # 改后
ed9576b663e646d7d4bbf1058a32c33a313899dcf5525f93adf25e047850b751
```

`binary_size` 248 与其他成员偏移零改动；json 可解析。

## §3 门禁读数

### 3.1 check

- 改后首次：`1 new errors + 34 frozen — FAIL`，新增 `DATA:N13a:UI3DModelNode::m_nTodo_064 字段契约断(语料->引用7次)`——语料仍是旧名。
- 按 #78 先例 `tools/run_apply_export_idalib.py`（RC=0、`Types exported: 906 structs`）+ `codegen headers` + `codegen cpp UI3DModelNode` 后：`0 new errors + 34 frozen(advisory), 110 warnings — PASS`。

### 3.2 scoped probe（改前/改后对照同一生成树）

`PROBE_ONLY=pal3/src/Misc/UI3DModelNode.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_UI3D_*.json`

| | 状态 | 错误数 | 错误多重集 |
|---|---|---|---|
| 改前（旧名，重新生成 cpp） | fail | 7 | UIButton.h:27 C2146/C2501×2；UIStaticFlex.h:19 同形3条；UI3DModelNode.cpp:263 C2440 `char`→`char*` |
| 改后（新名） | fail | 7 | **逐条相同** |

该单元改前即 fail（生成头文件的枚举类型问题 + 自身 263 行 C2440），本批未使其更差。

### 3.3 probe all 与 match（门禁失败处）

首次 match（未先 probe）：`matched 0/0`、`COMPILE-SKIP 165 (no obj)`——obj 目录被清空，读数作废，重跑。

`cli.py probe all` → **S2 cpp: 0/229 ok | own-fail 70 | imported-only 159**。根因：我执行的 `codegen headers` 按当前注解树重生成全部头文件，而 `UIButton.h`/`UIStaticFlex.h` 里成员类型 `UIButton_UIBUTTON_STATE`/`UIStaticFlex_State` 没有包含对应的扁平枚举头（`Misc/UIButton_UIBUTTON_STATE.h`、`Misc/UIStaticFlex_State.h` 存在但未 include），于是所有包含这两个头的单元全部预处理失败。

为拿到可解释读数，我在**生成文件**（非注解、非 codegen 源）临时补了两行 include：
`pal3/src/Misc/UIButton.h`、`pal3/src/Misc/UIStaticFlex.h` 各加 `#include "Misc/<Type>.h"`。随后 `probe all` → **159/229 ok | own-fail 70**；仍比批前基线 165/64 少 6 个 ok，属于这次头文件重生成与当前注解树之间的漂移，不由本条的 4 字节重命名引起。

`cli.py match`（/tmp/c144_match2.log:196-218）：

```
[L1 ratchet] previous 204 -> current 187
[L1 ratchet] population: previous matched=1232/1348 -> current matched=1158/1271
[L1 ratchet] coverage: previous carrier.paired=101 -> current 94
[L1 ratchet] 丢失函数 19 个(身份差分)
[L1 ratchet] 新增 L1 2 个
[L1 ratchet] REGRESSION: byte-perfect functions lost — investigate before committing
```

LOST 19 条抽样：`CCBPanelSlot::??_G@4469168`、`CCBResultWindow::SetDirty@4476192`、`CCBResultWindow::~CCBResultWindow@4475584`、`CCBUIPanel::FocusCurrentRole@4496272`、`CCBUIPanel::SetUserData@4495744`、`TaskBookUI::Reset@4547104`、`UIAnimateCtrlEX::SetTextBottom@5441936`、`UICoverFrm::SetCoverTexture@4512592`、`UISceneMap::GetSceneInfo@5389920` 等——**无一条属于 UI3DModelNode**，均为单元数 165→159 导致的 population 缩减。

判定：cards 要求 `L1 ≥ 204` 且 population 不缩；实测 187 且总体缩 ⇒ **门禁失败，整批回退**。

## §4 回退证据

```
$ git checkout -- data/annotations/structs/UI3DModelNode.json
$ sha256sum data/annotations/structs/UI3DModelNode.json
813a4d53fa4af5e33fd9e10b891941bab6debd14cafff156d977f8225c69f20e   # 与批前一致
$ git status --porcelain data/annotations/structs
 M data/annotations/structs/UIButton.json        # 仍只有 #123 遗留
$ python3 tools/run_apply_export_idalib.py      # RC=0（注解回滚≠IDB 回滚）
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 34 frozen(advisory), 111 warnings — PASS
```

回退后 IDB/语料已回到旧名（否则 check 会再报 N13a），check 恢复 PASS。

## §5 生成树副作用与交接

1. **未提交任何注解改动**；`data/annotations/structs` 与批前 diff 相同（仅 #123 的 `UIButton.json`）。
2. **生成树与批前不同**：`pal3/src` 由 `codegen headers` + `codegen cpp` 重新生成过；为恢复可编译性，我在两个生成头文件里临时加了对扁平枚举头的 include（见 §3.3）。这两行不属于注解真值，下次 `codegen headers` 会被覆盖。
3. **待修的 codegen 缺陷**（建议另开卡）：枚举成员类型 `UIButton_UIBUTTON_STATE`/`UIStaticFlex_State` 的声明头没有被 `UIButton.h`/`UIStaticFlex.h` include，导致任何全量头文件重生成都会让 229 个单元里绝大多数预处理失败。修法在 `pipeline/gen/`（成员类型 → 枚举类型头的 include 发射），修好后本批改名可重跑。
4. **建议**：本条命名证据（#141 §2）本身成立，等 codegen 枚举 include 修好、全量 probe 回到 165+ ok 后，只需重放 §2 diff 与 §3 门禁即可。

## §6 复跑本报告的命令

```bash
git status --porcelain data/annotations/structs
sha256sum data/annotations/structs/UI3DModelNode.json
PROBE_ONLY=pal3/src/Misc/UI3DModelNode.cpp python3 pipeline/probe_compile.py s2 --out /tmp/probe_UI3DModelNode.json
python3 pipeline/cli.py probe all
python3 pipeline/cli.py match
python3 pipeline/check_annotations.py | tail -1
```
