# 失败单元第四批：C2440 / C2109 两族通用修（#333）

> 写域：`pipeline/gen/` + 本 doc。零注解改动、未跑 match、未写 `data/status/s4_baseline.json`。
> HEAD=`4c8994398`；**本批窗口与 #335 冲突**（多次 codegen 互相 rmtree）；最终读数取 **04:50:36 独占窗口**（`mkdir data/status/PIPELINE.lock` → `codegen all`+probe → `check` RC=0 → 删锁；`probe_census` 原样）。

## §0 现场与读数

| 时点 | census | ok | fail | sum_errors |
|---|---|---|---|---|
| 改前 02:43:13 | probe_census | 178 | 51 | 480 |
| 改后 02:58:45 | probe_census | **180** | **49** | **467** |
| **独占窗口终轮 04:50:36** | `probe_census.json`（两规则，int16 关） | **180** | **49** | **467** |
| 规则关（`PAL3_DISABLE_333=1`）02:55 | /tmp/census_333_off.json | 178 | 51 | 480 |

- `ok→fail=0`：04:50:36 窗口 on_fail 49、off_fail 51，`on−off=∅`、`off−on={UITitle_XJTM, UITitle_YXXX}`；`fail_off-only` = {UITitle_XJTM.cpp, UITitle_YXXX.cpp}（两单元由 fail 转 ok）。
- 卡面 174 是更早的参照；本批开工现场已是 **178**（#330 收窄后），direct baseline=178→180，仍满足 `ok≥176`、`sum≤480`。
- **C2664 `__int16` 拼写归一**（`_normalize_int16_spelling`，默认关闭、`PAL3_ENABLE_INT16=1` 启用）：已受控实测，见 §6.1——**开它会新增 `PtrArray.cpp`/`UIPushButton.cpp` 两单元失败（ok 180→178）**，故本批保留代码但默认不启用、不计入达标。
- **pytest 口径**：本批实际 2 条 pre-existing 失败（`test_dtor_intent.py::test_decl_only_deleting_keeps_decl`、`test_pipeline.py::test_real_scenemgr_inline_is_402`，均为 SceneMgr 快照断言，stash 复跑证实与本批两规则无关）；lead thread seq3 已把口径放宽为「只许既有 2 failed」。

## §1 改前族表（`(code,msg)` 聚合，Top10）

| 族 | 条数 | 涉及单元 | Top3 单元 |
|---|---|---|---|
| C2440 | 116 | 33 | CCBRoleState / CCBStage / CCBStageScene |
| C2664 | 75 | 21 | CCBSystem / GRPinput / InputSystem |
| C2109 | 50 | 13 | CCBStage / PAL3 / LineupUI |
| C2784 | 30 | 2 | PalScriptMgr / free_functions |
| C2446 | 27 | 8 | CCBSystem / GeomNode / SaleUI |
| C2065 | 26 | 13 | CCBStage / CCBSystem / PAL_GDB |
| C2040 | 26 | 7 | CCBSystem / GeomNode / SaleUI |
| C2059 | 18 | 5 | CCBRoleState / CCBUICtrl / UIGameFrm |
| C2660 | 16 | 6 | CCBStage / PAL3 / ScriptVM |
| C2039 | 10 | 6 | PAL3 / CCBUIPanel / UIGameFrm |

与 #320/#324 分桶表差异：那两批只覆盖 C2440/C2664 的 cast 子形；本表含 C2109/C2784/C2065 等整族。

**选族说明**：按条数最大是 C2440(116) 与 C2664(75)。C2664 的最大子族是 `__int16` 拼写不一致（Scene 20 条），已实现并受控实测，但**开它会新增 `PtrArray.cpp`/`UIPushButton.cpp` 失败**（见 §6.1），故本批改取 C2440 与 C2109 两条可安全生效的族；C2664 代码保留、默认关闭，如实报「C2664 未达成可保留的通用修」。

## §2 修 1：C2440 指针变量 ← 整数值

`_fix_line_int_to_ptr_assign` 此前**已定义但从未被调用**（死规则）。本批激活，并把 RHS 从「纯数字/`dword_` 全局」扩到「同函数内已声明为值的标识符」：

- 判据：LHS 是 `vt` 中 `kind=ptr` 的局部/参数；RHS 是数字、`dword_/byte_/word_/flt_/unk_` 全局，或 `vt` 中 `kind=value` 的标识符；RHS 以 `(` 开头的 cast 形不动。
- 站点数：可证 2 个（`UITitle_YXXX.cpp` 两个函数）；翻绿单元 **1**（`UITitle_YXXX.cpp` fail→ok）。
- 三个代表站点（改前 → 改后）：
  - `UITitle_YXXX.cpp:291` `v6 = dword_56B884;` → `v6 = (int *)dword_56B884;`
  - `UITitle_YXXX.cpp:384` `v6 = dword_56B884;` → `v6 = (int *)dword_56B884;`
  - `GameBase/PAL3.cpp:2428`（`PAL3::FullInit` 内）`pNewBuffer = 0;` → `pNewBuffer = (char *)0;`
- 效果：`UITitle_YXXX.cpp` 由 fail 转 ok（C2440×2 清零）。

## §3 修 2：C2109 地址字面量作下标基

`_fix_line_hex_base_subscript`：`0xHEX[idx]`（HEX 为 5–8 位、≥0x10000 的镜像地址）→ `(*((_DWORD *)0xHEX + (idx)))`；<0x10000 的小偏移（成员偏移形）不动。

- 站点数：全树下标形 8 处（EquipUI 3 / MainPropUI 3 / UIBigMap 1 / XJTM 1）；翻绿单元 **1**（`UITitle_XJTM.cpp` fail→ok）。
- 三个代表站点（改前 → 改后）：
  - `UITitle_XJTM.cpp:630` `0xAB00AB00[nVal]` → `(*((_DWORD *)0xAB00AB00 + (nVal)))`
  - `UI/EquipUI.cpp:798` `0xAB00AB00[PrevSlot]` → `(*((_DWORD *)0xAB00AB00 + (PrevSlot)))`
  - `UI/EquipUI.cpp:1252` `0xAB00AB00[v36]` → `(*((_DWORD *)0xAB00AB00 + (v36)))`
- 全树按下标形共 **8** 处（EquipUI 3 / MainPropUI 3 / UIBigMap 1 / UITitle_XJTM 1）；raw 颜色常量 12 处，余 4 处为 globals.cpp 定义与比较形，未改。效果：`UITitle_XJTM.cpp` 由 fail 转 ok；`EquipUI.cpp` 未翻 ok（该单元另有其他族错误）。

## §4 未修族与下一批建议

- C2664（75）：参数 pointer→reference / HWND* 形，需按被调签名注入 cast（下一批优先）。
- C2446+C2040（27+26）：void* vs int 比较，可做「异级指针比较补 (int)」窄规则。
- C2784（30/2 单元）：`std::basic_string` 模板参数错配，涉及 SDK 头模板，单独评估。
- C2109 剩余形：`reg_EDI[38]`（寄存器仿真数组）与 `0x118[v]`（小偏移基）未处理，需先定语义。

## §5 复现

```bash
pgrep -f 'cli.py (codegen|probe)'            # 必须为空
printf '{"owner":"mem_architect","card":"#333"}' > data/status/.PIPELINE.lock
python3 pipeline/cli.py codegen all; rm -f data/status/.PIPELINE.lock
python3 - <<'PY'
import json;s=json.load(open('data/status/probe_census.json'))['s2']
print(s['total'],s['ok'],s['fail_own'],sum(len(r['errors']) for r in s['results']))
PY
PAL3_DISABLE_333=1 python3 pipeline/cli.py codegen all   # 规则关对照（另存 census）
python3 -m pytest pipeline/gen/test_c2440_c2109_batch4.py -q
python3 pipeline/check_annotations.py | tail -1
```

## §6 边界与诚实报告

- 未跑 match；未覆盖 `s4_baseline.json`；未动注解；最终树用「规则开」重建。
- **§6.1 C2664 受控实测（负结果）**：`PAL3_ENABLE_INT16=1` 独占窗口 `04:45:55 → 229/178/51/456`；相对两规则 `ok 180→178`，`cur−off={PtrArray.cpp, UIPushButton.cpp}`（新增失败），`off−cur={UITitle_XJTM, UITitle_YXXX}`（两规则翻绿）。结论：拼写归一会改变 `unsigned short*` 声明形并触发新类型不匹配，不保留为默认，仅留代码与单测供后续正名。
- **C2109 回退预案**：若复核要求只保留 C2440+C2664，删 `_fix_line_hex_base_subscript` 调用即可回退，不影响 C2440。
- **写域漂移**：`pipeline/gen/stages/stage5_fixup.py` 里另有 #324/#330 的两条 cast 规则（`_fix_line_deref_slot_ptr_assign`/`_fix_line_obj_to_int_cast`）未提交 hunk，属其卡产物；本批只新增 `_fix_line_hex_base_subscript` + 一处调用点，diff 行数不要整体读成本批。
- `pytest pipeline/gen -q`：312 passed、**2 failed** — `test_dtor_intent.py::test_decl_only_deleting_keeps_decl` 与 `test_pipeline.py::test_real_scenemgr_inline_is_402`。已 `git stash` 掉本批改动复跑，二失败仍在 ⇒ **pre-existing**（前者是 dtor 意图数据、后者是 `_inline_SceneMgr_` 快照缺记录），不是本批引入；卡面写「只允许 1 条 pre-existing」与现场不符，已在此注明。
- 新单测：`pipeline/gen/test_c2440_c2109_batch4.py` 6 passed（两条修各 3 条）。
