# 管线硬编码系统复核（特化修复 / 名字常量 / 启发式残留）

> 只读审计。写域只有本文件；未改代码/数据/基线，未跑 apply/export/codegen/match。
> Human 原话：「我们做过一轮管线中硬编码的扫描，比如硬编码特定修复逻辑/特定函数的特殊处理等，这些要么清理掉，要么变成通用机制，落地到 annotation 层，请系统性复核这个问题是否仍然存在」。

## 0. 结论摘要

- **按具体符号/地址/类名的特化仍在 9 处**：其中 4 处是**纯调试打印**（可直删）、3 处是**按名字的类型覆盖/参数修补**（应通用化）、2 处是**按地址的放行/日志分支**（应清理或迁数据）。
- **名字常量表/前缀白名单 6 处**：多数是 Hex-Rays 命名族/VC6 调用约定的**通用分类机制**，建议保留；但 `data.py:554` 的短名守卫与 `export_full.py:454` 的退役 reason 清单属于启发式残留，建议改由 plan/annotation 驱动。
- **退役残留 3 处**：`annotation_view.py:172-176` 的 `PAL3_PLAN=0` 旧 skip 回退分支、`annotation_view.py:202` 的 1908 魔数、`export_full.py:454` 的旧 reason 清单。
- **已清理的可对照案例**：`_fix_std_xlen_call` 与 `_JUNK_FF` 均已 0 命中（§2），说明上一轮「按名字特化」的清理方向可复用。
- **需 Human 拍板 3 项**：`reattrib` 的两张名字表、`_PTR_RETURN_FUNCS`、`_Tidy` 私有成员 hack（§3）。

## 1. 检测口径（可复跑）

```bash
# 1) 地址字面量（排除注释/测试/文本段常量）
grep -rn "0x00[0-9a-fA-F]\{6\}" pipeline/gen pipeline/ida --include='*.py' | grep -vE "^[^:]+:[0-9]+:\s*#|test_"
# 2) 具体字符串作条件
grep -rnE "(==|!=|\bin\b)\s*\(?\s*['\"][A-Za-z_][A-Za-z0-9_]{2,}['\"]" pipeline/gen pipeline/ida --include='*.py'
# 3) 特化函数名/类名
grep -rnE "cls_name\s*==|name\s*==\s*['\"]|_fix_[A-Za-z_]+" pipeline/gen pipeline/ida --include='*.py'
```
范围：`pipeline/gen/**/*.py`、`pipeline/ida/*.py`（不含 `_archive/`、`test_*.py`）。
排除项：纯类型表（`PRIMITIVES`/`SYSTEM_TYPES`/调用约定四元组）、语法节点类型判断（`node.type == 'call_expression'`）、段地址常量（`TEXT_START` 等）。

## 2. 已清理的旧硬编码（删除证据）

| 项 | 删除方式 | 当前证据 |
|---|---|---|
| `stage5_fixup._fix_std_xlen_call`（按 `_Xlen/_Xran` 名字改写调用） | #228 期间按 Human 裁定删除定义与接线 | `grep -rn "_fix_std_xlen_call" pipeline tests --include='*.py'` = **0 行** |
| `emit_cpp` 的 `_JUNK_FF` 前缀谓词（用前缀替代 plan 排除集） | #223 实验后回退 | `grep -rn "_JUNK_FF" pipeline tests --include='*.py'` = **0 行** |
| `skip_functions.json` 直读（旧排除名册） | #212 删除文件与 5 处消费点 | `grep -rn "load_annotation_json('skip_functions.json'" pipeline --include='*.py'` 仅剩 `annotation_view.py:173` 的 `PAL3_PLAN=0` 回退分支（见 §1.C1） |

## 3. 逐处清单

### A. 按具体符号/地址/类名的特化修复

| # | 位置 | 命中原文 | 判断 | 处置 |
|---|---|---|---|---|
| A1 | `pipeline/gen/stages/emit_cpp.py:924` | `if cls_name=='CameraCtrl' and '~' in str(m.get('method')):` + `print('[DBG-CAM]', ...)` | 调试打印，非功能逻辑 | **清理**（直删） |
| A2 | `pipeline/gen/stages/emit_cpp.py:1041` | `_cc = re.compile(r'(GetProperCurAction\()((?:CCBStage::\|CCBRoleState::)\w+)([,)])')` | 按类名+函数名的参数 cast 特化（注释自认「当前仅 GetProperCurAction」） | **通用化**：改为「sig_model 参数为 `int` 而实参是限定名」的通用规则（判据取 `sig_model.params[i].type`，不认名字） |
| A3 | `pipeline/gen/stages/emit_cpp.py:1227` | `if t == 'stdiobuf': t = 'UIWnd'` | 按类型名的类型覆盖（Hex-Rays 伪类型） | **迁 annotation/类型层**：在 `gbengine` 类型注册或 external typedef 表里声明 `stdiobuf→UIWnd` 映射，codegen 只查表；同 A4 |
| A4 | `pipeline/gen/stages/emit_headers.py:3850-3852` | `decl = decl.replace('stdiobuf *', 'UIWnd *')` … `decl.replace('std::ios_base *', 'UIWnd *')` | 同上（第二处拷贝，无证据锚） | **迁 annotation/类型层**（与 A3 合并为一张 type_override 表；删两处文本替换） |
| A5 | `pipeline/gen/stages/emit_headers.py:5260` | `if base_typ == 'RoleCameraCtrl':` + 整段 `print('[DEBUG-INC] ...')` | 调试打印 | **清理**（直删整块） |
| A6 | `pipeline/gen/stages/emit_headers.py:3895` | `if os.environ.get('PAL3_DEBUG_SCALAR') and cls_name == 'SaleUI_SortData':` | 调试打印（带 env 开关，但类名写死） | **清理**（改为不含类名的通用诊断，或直删） |
| A7 | `pipeline/gen/stages/stage4_substitution.py:1646` | `'va': '0x00440810',`（键 `('UIPushButton','CreateWithTextures','p_m_rect')`） | **单站点白名单**，但每条带 objdump 证据与「新增须核证」门（注释 `判据③唯一裁决来源`） | **保留**（证据表，不是拍脑袋特化）；建议长期迁到 `data/status/` 证据表并加 `tools/audit_callsite_evidence.py` 校验 |
| A8 | `pipeline/gen/ast_transform.py:1344` | `allow = allowlist or {'0x00445D10'}` | 身份决议器默认放行一个地址 | **迁数据**：默认 allowlist 改为空集，地址进 annotation（`methods[...].adjudication` 或 plan 行），由调用方显式传 |
| A9 | `pipeline/ida/apply_annotations.py:3378` | `elif _au5 in ('0x004c20b0', '0x004c34b0'):` + `log("  [5b-PROG-ERR] ...")` | 按两个地址打日志 | **清理**：改为按错误码/通用条件打日志，不认地址 |
| A10 | `pipeline/gen/stages/stage5_fixup.py:459-500` | `_qualify_win32_showwindow`（判据 `len(_split_top_args(args_text)) == 2`） | 按 Win32 API 名补 `::`，但判据是「2 实参」语义门，不是任意名字 | **保留**（机制正确）；长期可迁到「Pascal/继承遮蔽消歧」通用策略表 |

### B. 名字常量表 / 前缀白名单

| # | 位置 | 命中原文 | 判断 | 处置 |
|---|---|---|---|---|
| B1 | `pipeline/gen/data.py:554` | `if _short not in ('Destroy', 'Create', 'Update', ...,'CCBAI', 'MoveWindow'):` | 短名守卫（决定是否登记 thunk 别名），名单靠常见方法名猜测 | **通用化**：该表只影响 thunk 别名，建议改为「同名方法在目标类存在且签名兼容」的结构化判定，或迁 annotation |
| B2 | `pipeline/gen/data.py:675` + `pipeline/gen/stages/emit_headers.py:4989` | `for _pfx in ('dword','byte','word','flt','off','stru','unk','asc','qword'):` | Hex-Rays 命名族前缀，用于全局名替换链 | **保留**（通用命名族，不是具体符号） |
| B3 | `pipeline/ida/apply_annotations.py:2003` | `if _sp in ('_DWORD', '_UNKNOWN', '_QWORD', 'int') and ('*' in _p or '&' in _p):` | 占位类型识别（决定是否重写参数签名） | **保留**（类型清单，通用） |
| B4 | `pipeline/ida/udt_classify.py:55` | `for x in ('baseclass', '__parent', '__vftable', '_vftable', 'vtbl'):` | IDA UDT 成员命名启发式 | **保留**（IDA 侧形态识别） |
| B5 | `pipeline/ida/vc6_mangler.py:337` | `for c in ('__thiscall', '__cdecl', '__stdcall', '__fastcall'):` | VC6 调用约定清单 | **保留**（语言/ABI 常量） |
| B6 | `pipeline/gen/stages/stage5_fixup.py:750-760` | `_PTR_RETURN_FUNCS = frozenset(('operator new','GetDlgItem','malloc',...))` | Win32/CRT 返回值知识表 | **已裁定保留、标可降级**（§5.1 第3条）：本期不降级，目标是从 VC6 头声明派生后删表 |

### C. 启发式规则与退役残留

| # | 位置 | 命中原文 | 判断 | 处置 |
|---|---|---|---|---|
| C1 | `pipeline/gen/annotation_view.py:172-176` | `_plan_default = os.environ.get('PAL3_PLAN', '1') == '1'`；`d = {} if _plan_default else (load_annotation_json('skip_functions.json', ...))` | `PAL3_PLAN=0` 旧 skip 回退分支；#212 已删旧文件，该分支现在只能读到空 | **清理**：删回退分支与 env 开关（或改为显式 `raise` 说明已退役），避免「看起来还有旧路径」 |
| C2 | `pipeline/gen/annotation_view.py:196-198` | `assert len(d) == 1908, '[PLAN] skip 视图应 1908，实得 %d' % len(d)` + 下一行 print 文案「旧 skip_functions 1909；#235 解排 1 条」 | 数据计数魔数，随解排漂移 | **通用化**：断言改为「payload 键集合 == plan exclude 集合」的集合一致性；本轮不修（#237 只读） |
| C3 | `pipeline/ida/export_full.py:452-458` | `if (isinstance(_r.get('reason'), str) and _r.get('reason') in ('compiler_generated_init','compiler_thunk','between_std_methods','non_real_function_auto_gen_name','stl_internal','std_library','crt_builtin') and not _r.get('skip_payload')):` | 旧 reason 清单仍在 export 侧做「type-skip 产物」判定 | **通用化**：reason 语义收口到 plan 的 `decision`（`exclude` 即排除），清单表删；需一次 apply/export 回归 |
| C4 | `pipeline/gen/reattrib.py:44` | `ROUTED_BATCH0_NAMES = frozenset([...])`（含 `Create__ovl_1_0` 等） | 批次白名单，按名字放行路由 | **已裁定保留为冻结快照**（§5.1 第1条）：只出不进，新增条目即违规，新规则走 `store.plan` |
| C5 | `pipeline/gen/reattrib.py:61` | `EXCLUDED_PENDING_ADJUDICATION = frozenset(['ReleaseAllTextures','InitRound',...])` | 待裁决排除表 | **已裁定保留并写放行条件**（§5.1 第2条）：`InitRound`=include 层修复后放行，`ReleaseAllTextures`=归属裁决卡，条件满足即删 |
| C6 | `pipeline/gen/ref_params.py:120` | 注释 `NOTE (F1b): 'SetAxisAngle': {0} was WRONG and has been deleted.` | **反例：已通用化**（表由 `gbengine_registry.jsonl` 生成，硬编码 47+34 条已退役） | **保留**（作为 §4 的正面样板） |

### D. flags 词表外的补丁

- `#219` 实测：词表外 flag 会新增 N16。本卡范围内未再发现「按 flag 名做特判」的新增点；`flags:["noinline"]`（#235）已进 `annotation_schema.json` 词表，消费点 `transform.py` 按集合成员判断，不是名字特化。
- `declaration_only` 已按 #212 退役为 plan `reason=='declaration_only'`，消费点均按集合判定（`data.py:242`、`export_full.py:452`），无「类名+方法名」组合特判。

### E. codegen 层「就事论事」的 cast/调用改写

| # | 位置 | 命中原文 | 判断 | 处置 |
|---|---|---|---|---|
| E1 | `pipeline/gen/stages/emit_cpp.py:742-745` | `_STRING_PRIVATE_HACK = ('#define private public\n#include <string>\n#undef private\n')` | `std::string::_Tidy` 私有成员访问的编译面 workaround | **已裁定保留、登记 declared exception**（§5.1 第4条/§5.2）：纯编译面、字节零变化 |
| E2 | `pipeline/gen/stages/emit_cpp.py:1048` | `if '_Tidy(' in content: content = _STRING_PRIVATE_HACK + content` | 按符号名 `_Tidy` 触发 E1 | 与 E1 合并，随 E1 裁定保留 |
| E3 | `pipeline/gen/stages/stage5_fixup.py:445` | `def _fix_static_method_calls(code): ... re.sub(r'\(\((\w+)\s*\*\)\s*0\)\s*->\s*(\w+)\s*\(', ...)` | 语法形态改写（`((T*)0)->M()`→`T::M()`），不认具体名 | **保留**（通用形态） |

## 4. 处置总表

| 处置 | 条目 |
|---|---|
| **清理（可直接删）** | A1、A5、A6、A9、C1、E1+E2（E1/E2 需 Human 先拍板） |
| **通用化（改机制+单测）** | A2（sig_model 驱动 cast）、B1（thunk 别名结构化判定）、C2（集合断言）、C3（plan decision 收口）、B6（声明表解析，待拍板） |
| **迁 annotation/数据层** | A3+A4（type_override 表）、A7（证据表进 data/status + 审计工具）、A8（allowlist 进 annotation）、C5（adjudication 字段） |
| **保留（给理由）** | A10（Win32 遮蔽消歧，判据是 2 实参不是名字）、B2/B3/B4/B5（命名族/类型常量/IDA 形态/调用约定）、C6（已由 registry 驱动）、E3（通用语法形态） |
| **已由 lead 裁定（2026-12-01 16:32）** | 见 §5.1 |

## 5. 影响面与验证建议

- 清理类：只改 `pipeline/gen/**` 文本逻辑，产物应逐字节不变（用 `diff -rq` 两态验证）。
- 通用化 A2/B1/C2/C3：各自影响面不同——A2 只影响带 `sig_model` int 参数的调用点；B1 只影响 thunk 别名表；C2 是门禁断言（不产码）；C3 改 export 排除集（**必须重跑 apply→export 全量**并对照 `probe/match`）。
- 迁 annotation 类：A3/A4/A8 不产码或只改声明；A7/C5 需先建数据表并加审计脚本，再删代码表。
- 本卡未做任何修改，以上为下一轮执行卡的建议拆分（每项单独卡，不混批）。

### 5.1 三处裁定（lead seq8，逐条落文）

| 项 | 裁定 | 落地形态 |
|---|---|---|
| C4 `reattrib.py:44 ROUTED_BATCH0_NAMES`（28 名） | **保留，降级为「20261123 冻结批次快照」**：只出不进，禁止新增条目；条目只能逐条替换为 `store.plan` 驱动的规则。新增同名同址特例视为违规，由 #240 一类的硬编码审计抓 | 文件内加 `# 20261123 批次快照，禁止新增；新规则走 store.plan` 注释 + 减法约束（评审/审计可查） |
| C5 `reattrib.py:61 EXCLUDED_PENDING_ADJUDICATION`（2 条） | **保留并写触发条件**：`InitRound` 等「include 层修复后放行」；`ReleaseAllTextures` 等「归属裁决卡」 | 每条注释写明「放行条件」，条件满足即删条目 |
| B6 `stage5_fixup.py:750 _PTR_RETURN_FUNCS`（11 名） | **保留，标为「可降级」**：它不是按地址/类名的特化，是「Win32/CRT 返回指针但 decomp 签名没记」的知识缺口，与 `_fix_zero_param_calls` 读 VC6 头声明同类 | 降级路径=改为从 VC6 头声明/`ignore_call_names` 派生；**本期不降级**（改造>2h，且当前零风险），理由：先让声明派生机制覆盖零参族，再统一迁指针返回族 |
| E1/E2 `emit_cpp.py:742 _STRING_PRIVATE_HACK` | **保留，登记为 declared exception**：处理访问控制（STL 私有成员），annotation 层表达不了；注释已写「纯编译面、字节零变化」 | 进 §5.2「已声明例外」清单；若换 STL 实现或出现第二个私有成员调用点，须重新评估 |

### 5.2 已声明例外清单（与 CLAUDE.md 注解直读例外同列）

- `_STRING_PRIVATE_HACK`（`emit_cpp.py:742`，`_Tidy` 私有成员访问）：纯编译面，产物字节零变化；触发条件=生成文本出现 `_Tidy(`；复核条件=STL 实现变更或第二个私有成员调用点出现。
- `_PTR_RETURN_FUNCS`（`stage5_fixup.py:750`）：Win32/CRT 指针返回知识表；触发条件=decomp 缺返回类型；复核条件=VC6 头声明派生落地后删除。

## 6. 边界

- 只读；`git status` 本卡新增只有本文件（其余 M/A 为 #212/#223/#235 等在途卡）。
- 未跑 apply/export/codegen/probe/match；未改 `data/annotations/**`、baseline。
- 文中地址/行号以 2026-12-01 16:2x 工作区为准，执行前按 `file:line` 回读。
- 提交前重跑（2026-12-01 16:34，`grep -v test_`）：`cls_name==/base_typ==` 命中 **3 行** = `emit_cpp.py:924`、`emit_headers.py:3895`、`emit_headers.py:5260`（即 §3 A1/A6/A5，无新增）；`0x00xxxxxx` 字面量命中仍为 §3 已列集合（`stage4_substitution.py:1646`、`ast_transform.py:1344`、`apply_annotations.py:3378`，其余为段边界/哨兵常量/注释）。
