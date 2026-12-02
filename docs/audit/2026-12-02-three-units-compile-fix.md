# #302 三单元编译打通：嵌套枚举作用域限定 + gbLightObj 完整析构归位

落地单（#302）。目标：`gbLightObj.cpp` / `UITitle_JDHY.cpp` / `SkillUI.cpp` 三单元 fail→ok，`ok≥168`、ok→fail=0。
取证依据：#299 `docs/audit/2026-12-02-gblightobj-and-enum.md`。本卡只落两修 + 一处同源消歧（见 §3）。

## 0. 结论

| 门禁 | 改前 | 改后 |
|---|---|---|
| `probe_census` total/ok/fail_own | 229 / 165 / 64 | **229 / 168 / 61** |
| `sum(errors)` | 687 | **501** |
| `gbLightObj.cpp` | fail（C2039 起，70+ 条） | **ok，0 错** |
| `UITitle_JDHY.cpp` | fail（C2065/C2440） | **ok，0 错** |
| `SkillUI.cpp` | fail（C2065/C2440） | **ok，0 错** |
| `check_annotations` 尾行 | `0 new + 20 frozen, 110w — PASS` | `0 new + 20 frozen, 110w — PASS` |

ok→fail：0（61 个 fail 单元全部来自原 64 集：只少了这三个 + 另一个此前已 ok 的单元不变）。

## 1. 修①：gbLightObj 完整析构归位（注解）

### 1.1 根因
`0x00423880`（319B）是删除式析构 `0x00423860`（30B，`??_GgbLightObj@@UAEPAXI@Z`）调用的**完整析构体**：入口写本类两个 vptr（`[esi]=0x56ab34`、`[esi+8]=0x56ab28`）、SEH 序言、唯一调用者 `0x423863`。注解把它命名为 `ProcessFrame` 且无 `dtor` 身份 ⇒ `dtor_intent.should_route_dtor()` 不命中，按普通成员发射 `void gbLightObj::ProcessFrame()`，但类声明来自 SDK 头 `include/gbengine/gbSceneGraph.h`（无该成员）⇒ C2039 并级联 C2373/C2673/C2227。

### 1.2 改法
`data/annotations/structs/gbLightObj.json`：
- `methods["0x00423880"]`：`name` `ProcessFrame`→`~gbLightObj`，`flags` 补 `["dtor"]`，保留 `role:"complete_dtor"`、`product_of:"0x00423860"`。
- `methods["0x00423860"]`：`sig_model` 由 `void/thiscall/[]` 改为 `void */thiscall/[{"name":"flags","type":"int"}]`（删除式 ABI `??_G...PAXI@Z` = 返回 void*、参数 unsigned int；与 `UIFrameWnd`/`UITitle_JDHY` 等既有删除式条目约定一致）。不改会触发 `C8 同名同签双地址`（见 §3）。

### 1.3 为什么不选「补 SDK 头声明」
候选表（#299 §1.5）逐条否证：该类 vtable 6 槽无 `ProcessFrame`；全库唯一调用者是删除式 dtor；体形是 SEH+双 vptr+清理。补 SDK 头等于把 dtor 伴生侧伪装成公共方法，会让 `~gbLightObj` 失去完整形定义源（`??1` 侧无可发射体），故不选。`include/gbengine/gbSceneGraph.h` 未改。

### 1.4 读数
- `codegen` 后 `pal3/src/Misc/gbLightObj.cpp:10` 为 `gbLightObj::~gbLightObj()`，文件内不再有 `ProcessFrame` 定义；`probe_census` 该单元 `ok`、0 错。
- `grep -rn ProcessFrame pal3/src/Misc/gbLightObj.cpp` = 0 命中。

## 2. 修②：嵌套枚举值作用域限定（生成器）

### 2.1 根因
`UIPushButton.json#nested_types.UIPUSHBUTTON_STATE`（kind=enum，值 `PUSH_UP/PUSH_DOWN/NUMSTATE`）在 `UIPushButton.h:22-27` 已发成类内枚举；`UIPushButton` 成员函数内裸用可解析（该单元 ok）。但 `UITitle_JDHY.cpp:1567/1569`、`SkillUI.cpp:803/889` 在**别的类成员函数**里裸写 `PUSH_UP/PUSH_DOWN`，不在任何类作用域 ⇒ C2039/C2065，并把未知名当 int ⇒ C2440。另 `UIPUSHBUTTON_STATE` 被 IDB 当顶层 UDT，生成器额外发出伪类 `UIPUSHBUTTON_STATE.h`（`class + char _tail_000[1]`）。

### 2.2 改法
1. `pipeline/gen/stages/stage4_substitution.py`：
   - 新增 `_load_nested_enum_consts()`：经 `annotation_view.iter_structs` 读全部 `nested_types(kind==enum)`，建 `{值名: 属主类}`；**仅全库唯一值**入表（`NUMSTATE`/`NORMAL` 跨两类同名，跳过，不猜归属）。
   - `_collect_token_edits.visit` 新增 `identifier` 分支：非声明位、非已限定形（父节点非 `qualified_identifier`）⇒ 改写为 `Owner::NAME`（`PUSH_UP`→`UIPushButton::PUSH_UP`）。
2. `pipeline/gen/stages/emit_headers.py`：类头循环新增「嵌套枚举不独立成类单元」判据：`get_type_registry().enum_entry(cls_name)` 为 `form=='nested'` 且 `owner_cls != cls_name` ⇒ skip。`UIPUSHBUTTON_STATE.h` 不再生成，`UIPushButton.cpp` 的对应 include 一并消失。

### 2.3 为什么不发「全局 enum」
实测 MSVC6（`/tmp/e.cpp`、`/tmp/e4.cpp`）：
- 全局 `enum UIPUSHBUTTON_STATE{PUSH_UP...}` + 类内同名枚举 ⇒ 赋值报 `C2440 cannot convert from 'enum UIPUSHBUTTON_STATE' to 'enum UIPushButton::UIPUSHBUTTON_STATE'`；
- 再加 `using UIPushButton::PUSH_UP;` ⇒ `C2874 using-declaration causes a multiple declaration`。
⇒ 枚举值必须按属主类限定；限定形 `UIPushButton::PUSH_UP` 编译通过（`/tmp/e2.cpp`）。

### 2.4 读数
- `pal3/src/Misc/UITitle_JDHY.cpp:1566`：`this->m_unk_0x25DA4.m_state = UIPushButton::PUSH_DOWN;`；`SkillUI.cpp:803`：`this->m_aResultButton[0].m_state = UIPushButton::PUSH_UP;`。
- 两单元 `probe_census` 均 `ok`、0 错；`UIPUSHBUTTON_STATE.h` 已从树中删除（`ls` 不存在）。

## 3. 同源消歧：删除式析构 ABI

改名后 `0x00423860/0x00423880` 同名同签，`check` 报 `C8:gbLightObj:~gbLightObj:... 同名同签双地址`（1 new error ⇒ FAIL）。把删除式条目 `sig_model` 改为 `void*(int flags)` 后 C8 消失，`check` 回 `0 new + 20 frozen,110 warnings — PASS`。该条属修①的必要组成（否则门禁不过），不是范围外改动。

## 4. 等价性与影响面（tree_sha）

`tree_sha` 定义：`sha256` over 排序后的 `"<相对路径> <文件sha256>\n"`，排除 `_manifest.json`（脚本 `/tmp/tree_sha.py`）。

```
tree_sha_before 0affe701e3613c82a99ec2785a0ab369371d1d5ae123ab4e72e5ce0d6ee95e74  (995 files, /tmp/t300_before)
tree_sha_after  3d0c9b1147315edf7b9055cddf4841cba5eee5acae4d9444eee8bf16caa0072a  (994 files, pal3/src)
```

`diff -rq /tmp/t300_before pal3/src` 共 12 行，逐条归因：

| 文件 | 归因 |
|---|---|
| `Misc/gbLightObj.cpp` | 修①（完整析构体归位） |
| `Misc/UITitle_JDHY.cpp`、`Misc/SkillUI.cpp`、`Misc/LineupUI.cpp` | 修②（枚举值限定/NUMSTATE 常量形） |
| `Misc/UIPushButton.cpp`、`Misc/CCBFiveNimbusWindow.cpp` | 修②（`UIPUSHBUTTON_STATE.h` include 消失） |
| `Misc/UIPUSHBUTTON_STATE.h` | 修②（伪类文件删除） |
| `Misc/EffBinkNode.cpp/.h`、`Render/RenderTarget2.cpp/.h` | **现场漂移**：本卡跑 `apply→export` 刷新 decomp（IDB 现名 `Destroy`/`EffBinkNode::Destroy`）后生成文本变化，非本两修语义；改前快照来自 #300 期，未含这次 IDB 刷新 |
| `_manifest.json` | 产物清单（含 sha/generated_at），必然变 |

## 5. 边界

- 未跑 `match`、未写 `data/status/s4_baseline.json`、未改 `include/gbengine/gbSceneGraph.h`、未改 `pipeline/gen/` 以外规则。
- `apply→export` 使用系统 `python3`（`/home/peng/.local/ida-mcp-venv/bin/python` 符号链接损坏，执行即 `SyntaxError`），`APPLY_RC=0`（907 structs / 67 enums）。
- `probe_census` 的 `generated_at` 为空串是现有工具行为（census 未写该顶层字段的另一处），读数以 `codegen` 内部 probe 与随后 `probe all` 两次一致为准（均 229/168/61/501）。

## 6. 复现命令

```bash
python3 tools/run_apply_export_idalib.py           # apply+export（~6min）
python3 pipeline/cli.py codegen all                # 产物生成（内部跑 probe s2）
python3 pipeline/cli.py probe all                  # 全量普查 229/168/61/501
python3 pipeline/cli.py check                      # 尾行 0 new + 20 frozen,110w — PASS
python3 /tmp/tree_sha.py pal3/src                  # tree_sha_after
diff -rq /tmp/t300_before pal3/src                 # 12 行，见 §4
```
