# 管线特异性穷举 + 二进制机制到 C++ 源形态的映射（#291，只读）

> 只读：未改 `pipeline/**`、未改 `data/annotations/**`、未跑管线。
> 范围：`pipeline/gen/stages/*.py`、`pipeline/gen/ast_transform.py`、`pipeline/gen/codegen.py`、`pipeline/ida/export_full.py`、`pipeline/ida/apply_annotations.py`（不含 `_archive/`、`test_*.py`）。
> 基线：`docs/audit/2026-12-01-pipeline-hardcode-audit.md` 的 11 行/10 分支——本次重扫发现其中多数已在此后批次清理（§1.2 逐条给复跑命令与 0 命中）。

## 0. 结论摘要

- **功能性特化现存 11 处**（§1.1 S1–S11）：**必删 1**（S1 调试打印）、**应通用化 3**（S3 短名表、S8/S9 按 API 名的参数 cast）、**应迁 annotation 1**（S4 类→模块表）、**保留并附理由 6**（S2 单站点证据白名单、S5/S6 冻结批次表、S7 Win32 返回表、S10 数据化策略样板、S11 遮蔽消歧）。
- **名字常量表 5 处**（§1.3 N1–N5）：4 处属 ABI/命名族/展示常量（保留），1 处（N1 类→模块）应迁数据（与 S4 同一件事）。
- **旧特化现状（§1.2 实测）**：7 类中 5 类已彻底清除（`SaleUI_SortData`/`GetProperCurAction`/`PAL3_PLAN`/`1908`/`ast_transform` 默认放行 0 命中）；`stdiobuf` 已转 `hardcode_policies.json` 数据表；`CameraCtrl` 只剩 `collect.py:65` 模块表（S4）；`RoleCameraCtrl` 只剩 docstring 说明。
- **映射表**（§3）覆盖七类机制：vtable、COMDAT、删除式/完全形对偶、RTTI/adjustor、模板特化、CRT 边界、名字修饰。

## 1. 穷举清单

### 1.0 对旧审计 11 行的逐条对账（`docs/audit/2026-12-01-pipeline-hardcode-audit.md`）

| 旧# | 原位置 | 现状（本节新编号/证据） |
|---|---|---|
| A1 | `emit_cpp.py` CameraCtrl 调试 | 已删（`grep` 仅测试/模块表） |
| A2 | `GetProperCurAction` cast 正则 | 已删 → 通用规则 `hardcode_policies.json → pmf_address_to_int_param`（S10） |
| A3/A4 | `stdiobuf`/`std::ios_base` 文本替换 | 已迁 `hardcode_policies.json → type_aliases`（S10） |
| A5 | `RoleCameraCtrl` 调试块 | 已删（剩 docstring 说明） |
| A6 | `PAL3_DEBUG_SCALAR` + `SaleUI_SortData` | 已删（0 命中） |
| A7 | `stage4_substitution` 单站点 VA 白名单 | 保留 → **S2** |
| A8 | `ast_transform` 默认 `{'0x00445D10'}` | 已删（仅测试夹具） |
| A9 | `apply_annotations` 两地址日志 | 已删（0 命中） |
| A10 | Win32 `::ShowWindow` 限定 | 保留 → **S11** |
| B1 | `data.py` 短名白名单 | 仍在 → **S3**（应通用化） |
| B2–B5 | 命名族/占位类型/IDA 形态/调用约定表 | 保留（§1.3 N2–N4 同族） |
| B6 | `_PTR_RETURN_FUNCS` | 保留 → **S7** |
| C1 | `PAL3_PLAN=0` 回退 | 已删 |
| C2 | `1908` 魔数断言 | 已删（改集合相等） |
| C3 | export 旧 reason 清单 | 已 plan 驱动（`export_full.py:452` 现按 `decision=='exclude'`） |
| C4/C5 | `reattrib` 两表 | 保留 → **S5/S6** |
| C6 | `ref_params` 硬编码表退役 | 样板保留 → **S10** 同型 |


### 1.1 现存特化（file:line + 原文 + 分类）

| # | 位置 | 原文（截取） | 分类 | 依据 |
|---|---|---|---|---|
| S1 | `pipeline/gen/stages/emit_headers.py:3003` | `if os.environ.get('PAL3_EMIT_TRACE') == cls_name:` | **必删** | 调试打印；类名作开关，对产物无影响 |
| S2 | `pipeline/gen/stages/stage4_substitution.py:1646` | `'va': '0x00440810',`（键 `('UIPushButton','CreateWithTextures','p_m_rect')`） | **保留并说明理由** | 单站点白名单，但每条带 objdump 证据（`:1648-1660`）与「新增须 `tools/audit_callsite_evidence.py` 核证」门（`:1640-1641`），属证据表不是拍脑袋特化 |
| S3 | `pipeline/gen/data.py:554` | `if _short not in ('Destroy', 'Create', 'Update', 'Render', 'Init', ...):` | **应通用化** | 用「常见方法名猜测」决定是否登记短名 thunk 别名；判据可换成「目标类存在同名方法且签名兼容」 |
| S4 | `pipeline/gen/stages/collect.py:65` | `'Camera': 'Scene', 'CameraCtrl': 'Scene', 'CameraSystem': 'Scene',` | **应迁 annotation** | 类→模块目录映射是数据（影响 `#include` 与文件归属），不应在代码里维护字符串表 |
| S5 | `pipeline/gen/reattrib.py:44` | `ROUTED_BATCH0_NAMES = frozenset([...])` | **保留并说明理由** | 冻结快照：只出不进，新增条目即违规（`#237` 裁定） |
| S6 | `pipeline/gen/reattrib.py:61` | `EXCLUDED_PENDING_ADJUDICATION = frozenset(['ReleaseAllTextures', 'InitRound'])` | **保留并说明理由** | 每条都写了放行条件（include 层修复/归属裁决） |
| S7 | `pipeline/gen/stages/stage5_fixup.py:754` | `_PTR_RETURN_FUNCS = frozenset(('operator new', 'GetDlgItem', 'malloc', ...))` | **保留待派生** | Win32/CRT 返回值知识表；目标是从 VC6 头声明派生后删表（`#237` 已裁定本期不降级） |
| S8 | `pipeline/gen/stages/stage4_substitution.py:516` | `_NEWTEXTURE_RE = re.compile(r'\bNewTexture\(\s*([A-Za-z_]\w*)\s*\)')` | **应通用化** | 按 API 名给实参加 `(const char *)`；判据应改为「实参标识符类型 ≠ 头声明形参类型 ⇒ 按声明 cast」 |
| S9 | `pipeline/gen/stages/stage4_substitution.py:531` | `_SETLIB_RE = re.compile(r'\bSetLibFolder\(\s*(&[\w\->.\[\]]+)\s*([,)])')` | **应通用化** | 同上（`SetLibFolder(const char*)` 实参为成员址） |
| S10 | `pipeline/gen/hardcode_policies.py:14` + `.json` | `def load()` / `type_aliases()` / `pmf_cast_rule()` | **保留（正面样板）** | 数据化落点：代码只做通用匹配，名字/类型覆盖在 JSON，每条带 reason/evidence |
| S11 | `pipeline/gen/stages/stage5_fixup.py:501` | `def _qualify_win32_showwindow(code)`（判据在 `:478 _split_top_args`，`:459` 附近为 2 实参门） | **保留** | 判据是「2 实参」的语义门 + `::` 消歧，不认任意名字 |

### 1.2 旧特化的现状（逐条实测，命令见下）

```bash
# 口径 A：全量（含 test_*.py 与 _archive/），与 QA 复跑一致
grep -rn "$p" pipeline/gen pipeline/ida --include='*.py'

# 口径 B：生产面（排除 test_*.py 与 _archive/），本表采用
grep -rn "$p" pipeline/gen pipeline/ida --include='*.py' \
  | grep -vE 'test_[^/]*\.py|/_archive/'

# 其中 non-comment = 在上式后再过滤掉「行首注释」
... | grep -vE ':[0-9]+:[[:space:]]*#'
```

口径 B 的实跑输出（2026-12-02 11:20，逐行粘贴）：

```
CameraCtrl         total=7   non-comment=2
RoleCameraCtrl     total=5   non-comment=1
SaleUI_SortData    total=0   non-comment=0
stdiobuf           total=4   non-comment=0
GetProperCurAction total=0   non-comment=0
0x00445D10         total=1   non-comment=0
PAL3_PLAN          total=0   non-comment=0
1908               total=0   non-comment=0
```

口径 B 的 non-comment 命中只有两行（完整原文）：

```
pipeline/gen/stages/collect.py:65:    'Camera': 'Scene', 'CameraCtrl': 'Scene', 'CameraSystem': 'Scene',
pipeline/gen/stages/emit_headers.py:575:    旧实现查 ida_structs.json 名字集——名字错配时(RoleCameraCtrl vs RoleCamera)
```

（`emit_headers.py:575` 是 docstring 内的说明文字；口径 B 下 `0x00445D10` 的 1 条命中是 `pipeline/ida/export_full.py:482` 的注释，非注释命中 0，测试夹具 `test_identity_resolver.py:73` 已被口径 B 排除。）

| 模式 | 口径 A total / non-comment（QA 复跑） | 口径 B total / non-comment（生产面） | 结论 |
|---|---|---|---|
| `CameraCtrl` | 18 / 11 | 7 / 2 | 生产面只剩 `collect.py:65` 模块表（S4）+ docstring |
| `RoleCameraCtrl` | 7 / 2 | 5 / 1 | 只剩 docstring |
| `SaleUI_SortData` | 0 / 0 | 0 / 0 | 已删 |
| `stdiobuf` | 4 / 0 | 4 / 0 | 仅注释；数据化映射在 `hardcode_policies.json`（S10） |
| `GetProperCurAction` | 0 / 0 | 0 / 0 | 已删 |
| `0x00445D10` | 5 / 4 | 1 / 0 | 全在测试（`test_identity_resolver.py`） |
| `PAL3_PLAN` | 0 / 0 | 0 / 0 | 已删 |
| `1908` | 0 / 0 | 0 / 0 | 已删 |

结论：旧审计列的 **7 类特化**中，5 类已彻底清除；`stdiobuf` 已转数据表；`CameraCtrl`/`RoleCameraCtrl` 生产面只剩 `collect.py:65` 模块表（S4，待迁）与一行 docstring 说明。

### 1.3 名字常量表与分类

| # | 位置 | 内容 | 分类 |
|---|---|---|---|
| N1 | `pipeline/gen/stages/collect.py:60-70` | 类名→模块（`'Actor':'Role'` 等约 90 条） | 数据表（应迁 annotation，见 S4） |
| N2 | `pipeline/gen/stages/emit_headers.py` 的 `_SECTION_NAMES` | 段名→注释标题 | 展示用常量，保留 |
| N3 | `pipeline/gen/ida/vc6_mangler.py:337` | 四个调用约定名 | ABI 常量，保留 |
| N4 | `pipeline/ida/udt_classify.py:55` | `baseclass/__vftable/...` | IDA 形态识别，保留 |
| N5 | `pipeline/gen/annotation_view.py` 的 plan 读点 | 无名字特化 | 已 plan 驱动（`#246` 后） |

## 2. 应通用化的可执行设计

### D1（对应 S1）删调试打印
- 输入：无。
- 判定：—。
- 输出：删除 `PAL3_EMIT_TRACE` 分支；如需保留诊断，改为 `PAL3_EMIT_TRACE=1` 打印全部类（不含类名比较）。
- 替代：`emit_headers.py:3003` 的 `== cls_name`。

### D2（对应 S3）thunk 短名登记改为结构化判定
- 输入：`methods[].addr/name/sig_model`、`bases`、`functions` 的目标名。
- 判定：`同短名在目标类 methods 中存在` 且 `sig_model 参数个数/类型与 thunk 目标一致` 且 `目标不在 base 链的同名虚槽`。
- 输出：登记/不登记短名别名（`self.thunks`），不再读方法名白名单。
- 替代：`data.py:554` 的 30 个方法名元组。

### D3（对应 S4）类→模块映射迁注解
- 输入：`structs/<Cls>.json` 新增可选字段 `module`（`UI/Combat/Scene/...`）。
- 判定：字段存在即用之；缺失时回退到 `bases` 祖先的 `module`（同族继承）。
- 输出：`#include` 目录与 cpp 文件归属由字段决定。
- 替代：`collect.py:65` 的字符串表（迁移期可保留表作 fallback，但一旦覆盖率达 100% 即删）。

### D4（对应 S8/S9）参数 cast 由「声明形」驱动
- 输入：被调函数的 `sig_model.params[i].type`（或 VC6 头声明）、调用实参的 AST 类型。
- 判定：实参类型与形参类型「不可隐式转换」（指针↔整型/`unsigned char*`↔`char*`/枚举↔整型）⇒ 加显式 cast；已是同型或已有 cast ⇒ 跳过（幂等）。
- 输出：`Call` 节点第 i 实参包 `(T)`。
- 替代：`_NEWTEXTURE_RE`、`_SETLIB_RE` 两个按 API 名的正则（这两处只是该规则的两个实例）。

### D5（对应 S2）单站点证据表迁 `data/status/`
- 输入：`data/status/callsite_evidence.json`（每条 `cls/method/var/va/stride/evidence[]`）。
- 判定：`(cls,method,var)` 命中即应用；校验脚本 `tools/audit_callsite_evidence.py` 保证新增条目必须带 objdump 原文。
- 输出：同 `_PTR_DISGUISE_STRIDE4` 行为。
- 替代：`stage4_substitution.py:1642-1660` 的内嵌字典（行为不变，仅数据搬家）。

### D6（对应 S5/S6/S7）冻结表加机检
- 输入：`reattrib.py` 的两张 frozenset 与 `stage5` 的 `_PTR_RETURN_FUNCS`。
- 判定：`ROUTED_BATCH0_NAMES` 只允许减少（`len` 单调不增断言）；`EXCLUDED_PENDING_ADJUDICATION` 每条必须带「放行条件」注释；`_PTR_RETURN_FUNCS` 每条登记派生来源。
- 输出：CI 级断言 + doc 证据链。
- 替代：无（保留现状，只加约束）。

### D7（对应 N1）模块表最终删除的前置
- 输入：D3 落地后的 `module` 覆盖率。
- 判定：`grep -c '"module"' data/annotations/structs/*.json` 覆盖全部 `collect.cls_to_module` 键。
- 输出：删 `collect.py:60-70` 表。
- 替代：同上。

## 3. 二进制机制 → 注解字段 → C++ 源形态（七类）

| 机制 | 二进制可观测事实（判据） | 需要的注解字段 | 发射阶段/形态 |
|---|---|---|---|
| **vtable 布局** | `.rdata` 连续槽数组 + 构造器 `mov [ecx],<vtable VA>`；槽值落在 `.text` | `vtables[].addr`、`slots[].addr/name`、`bases[]` | `emit_headers` 生成 `class Cls : public Base { virtual R f(...); }` 顺序按槽位；`stage1/3` 把 `*(vtbl+n)(this,...)` 还原为 `this->f(...)` |
| **COMDAT 折叠** | 多个符号指向同一地址（ICF）；`??_G`/`??1` 同体不同名 | `methods[].role`（complete_dtor/scalar_deleting_dtor）、`product_of`、`declaration_only`（已退役为 plan） | 一个源 `~Cls()` 发两个入口：`??1`（complete）与 `??_G`（deleting，`role=scalar_deleting_dtor, product_of=??1`）；伴生侧只声明不定义 |
| **删除式/完全形对偶** | 删除式 30B 模板：`call <完全形>; test byte[esp+8],1; push this; call operator delete; ret 4` | `role` + `product_of` + `methods[].addr` | `stage1` 只发一个源级 `~Cls()`；`emit_headers` 用 `role/product_of` 补 `~Cls()` 的声明形，不重复发删除式 |
| **RTTI 与 adjustor thunk** | `sub ecx,N; jmp <目标>`；`.rdata` 的 `??_R4` 描述符（多继承偏移） | `role=adjustor_thunk`、`product_of`、`bases[].offset`（多继承） | `emit_headers` 不发明名字；thunk 归伴生侧（`declaration_only`）；多继承基类按 `bases[].offset` 生成 |
| **模板特化** | 同一份机器码被多个实例共享（`std::vector<T>` 各 T 折叠） | `template_bases.json` 的 `mangled→template` 映射、`methods[].name` | `stage2/4` 把折叠体展开为 `template<class T> ...` 声明 + 显式实例化；`sig_model` 的 `this` 类型按实例替换 |
| **CRT 边界** | 函数体落在 CRT 特征段/含 `__crt` 调用链；`crt_runtime` 等 reason 在 plan | plan 的 `decision=exclude` + `reason`；`functions.json` 不登记 | `export_full` 按 plan 排除，不导出；`emit_*` 不为其发言明；边界不得靠名字猜（§4） |
| **名字修饰** | `?f@Cls@@QAEXXZ`（thiscall）/`?f@Cls@@SAXXZ`（static）/`??_G`；`ret N` 字节 | `sig_model.{return,cc,params[],varargs}`、`methods[].name` | `codegen` 由 `sig_model` 生成声明：`cc` 决定 `__thiscall/__cdecl/__stdcall`；`params` 决定形参表；名字修饰只作校验（`expected_symbols`） |

## 4. 必须留在 codegen（不能迁 annotation）的部分与判据

**判据：只依赖单个函数体/单条语句的纯语法修补，且不需要跨单元类型信息或链接期事实。**

| 保留项 | 位置示例 | 为什么不能迁 |
|---|---|---|
| 显式 cast 的语法形态（`(T)x` 的括号位置） | `stage5_fixup._fix_c2440_casts` | 纯 AST 重写；注解只提供「类型是什么」，不提供「括号写在哪」 |
| `LOBYTE(x)=y; return x;` → `return y;` | `stage4_substitution._fix_lobyte_return` | thunk#2 的寄存器语义坍缩，纯局部等价变换 |
| `x = [0]`（数组成员标量赋值） | `stage4_substitution._fix_member_assign_forms` | 依赖 Hex-Rays 渲染形态的局部修正 |
| 语句级 `dword` 槽/指针存储形 | `stage5_fixup._fix_line_dword_*` | 需要「本行类型 + 本函数 lvars」，跨函数无意义 |
| Win32 遮蔽消歧 `::ShowWindow` | `stage5_fixup._qualify_win32_showwindow` | 语法层名字查找结果，注解不表达「这里被成员函数遮蔽」 |
| 文件/段排版与声明顺序 | `emit_headers` 的 section 排序 | 影响字节布局但由源结构决定，不是语义事实 |

**反例（不应留在 codegen）**：类型覆盖（`stdiobuf→UIWnd`）、排除决策（`skip_functions` 旧名册）、归属（`_todo_` 改名）、dtor 角色——这些已在 #246/#251/#254 迁到 `hardcode_policies.json`/plan/`role+product_of`。

## 5. 复跑命令

```bash
# 现存特化扫描
grep -rnE "(cls|class|method|mname|name)\w*\s*==\s*['\"][A-Za-z_]" pipeline/gen pipeline/ida --include='*.py' | grep -v ':#'
grep -rnE "'0x00[0-9a-f]{6}'" pipeline/gen pipeline/ida --include='*.py' | grep -v ':#'
# 已清理复核（应全 0）
for p in CameraCtrl RoleCameraCtrl SaleUI_SortData stdiobuf GetProperCurAction 0x00445D10 PAL3_PLAN; do
  grep -rn "$p" pipeline/gen pipeline/ida --include='*.py' | grep -v ':#' | wc -l; done
```

## 6. 待 Human 拍板

1. **D3** 是否新增 `structs/*.json` 的 `module` 字段（schema 变更，需 #254 同类门禁配合）。
2. **S2/D5** 是否把单站点证据表搬到 `data/status/`（行为不变，纯数据搬家）。
3. **D6** 是否接受「冻结表只减不增」的 CI 断言（会让新增路由必须走新机制）。
