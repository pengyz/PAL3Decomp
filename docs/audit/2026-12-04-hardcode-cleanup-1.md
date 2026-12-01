# 管线硬编码清理第一批（#246）

**结论**：A 的 4 处纯调试打印已删除，两态 `tree_sha` 相同；B 的 3 处名字/类型覆盖已迁到 `pipeline/gen/hardcode_policies.json`（规则级、带证据），代码侧只按通用条件判定，两态 `tree_sha` 与 `cpp` 数完全相同；`check_annotations` 无新增错误；未动 `data/annotations/**`、未跑 `match`。

## A. 4 处纯调试打印（已删，零产物影响）

| 位置 | 原内容 | 删后源码 grep |
|---|---|---|
| `pipeline/gen/stages/emit_cpp.py:924` | `if cls_name=='CameraCtrl' and '~' in ...: print('[DBG-CAM]', ...)` | 0 |
| `pipeline/gen/stages/emit_headers.py:5259` | `if base_typ == 'RoleCameraCtrl': ... print('[DEBUG-INC] %s ...')` | 0 |
| `pipeline/gen/stages/emit_headers.py:3894` | `if os.environ.get('PAL3_DEBUG_SCALAR') and cls_name == 'SaleUI_SortData': sys.stderr.write(...)` | 0 |
| `pipeline/ida/apply_annotations.py:3377` | `elif _au5 in ('0x004c20b0', '0x004c34b0'): log("  [5b-PROG-ERR] %s: %s" ...)` | 0 |

判定命令与输出：

```bash
$ grep -rn "DBG-CAM\|DEBUG-INC\|DEBUG_SCALAR\|5b-PROG-ERR" pipeline --include='*.py' | wc -l
0
```

（`pipeline/_logs/` 与 `__pycache__` 里的历史命中不算源码；`apply_annotations` 的 `elif` 只做错误日志，删除不影响控制流。）

**等价性（同一注解状态两态对照）**：开工时盘上的树 `3b868da5…` 是 2026-12-01 15:52 生成的旧树，期间注解已被其它卡修改，不能当基线。故把四处打印原样插回后跑一次 `codegen all`，再删掉再跑一次：

```
插回（legacy）: codegen rc=0, cpp=234, files=1000, tree_sha 12b3888a9e56522dfd8d83fbf8a96cabd43f2bbce93051ea427c14cf097ab447
删除（本卡）  : codegen rc=0, cpp=234, files=1000, tree_sha 12b3888a9e56522dfd8d83fbf8a96cabd43f2bbce93051ea427c14cf097ab447
```

`tree_sha` 计算口径：`find pal3/src -type f` 排除 `_manifest.json` 后按路径排序，对「路径+字节」累计 sha256。

## B. 三处名字/类型覆盖 → 数据表驱动

### B1 PMF 地址实参 → int 形参的 cast（原 `emit_cpp.py:1041` 写死 `GetProperCurAction`）

**为什么需要**：被调函数第 1 个形参在注解里是 `int`，Hex-Rays 把「成员函数地址」实参渲染成 `Class::Method` 时省略了原始源码已有的显式 cast；MSVC6 不做隐式转换（C2664）。原始证据：`asm/pal3/decomp/CCBStage_ClearTaskForRoleAllint_00500ad0.json` 里是 `(int)CCBStage::ProcTurnToRole`。

**数据化**：`pipeline/gen/hardcode_policies.json` 的 `call_arg_casts` 条目 `rule: pmf_address_to_int_param`，含 `condition`/`reason`/`evidence`；`pipeline/gen/hardcode_policies.py` 是唯一读点。

**代码侧通用判定**（`emit_cpp.py`，无具体名字）：
1. 匹配 `Callee( A::B ,` 形态；
2. `A::B` 必须是 `store.method_sigs` 里的已知成员函数地址；
3. `Callee` 的第 1 个形参类型为 `int`（`sig_model`/签名回填的签名串解析）；
4. 满足则插 `(int)`。

### B2 `stdiobuf / std::ios_base → UIWnd`（原 `emit_cpp.py:1227`、`emit_headers.py:3850`）

**为什么需要**：Hex-Rays 对 fp 铸造桩渲染出的伪类型名，真类型是 `UIWnd`；PAL3/PAL3A 注解与 PDB 都没有 `stdiobuf` 类（见 `docs/audit/2026-12-03-codegen-tree-p0.md` #223 一节）。

**数据化**：`hardcode_policies.json` 的 `type_aliases` 两条（`stdiobuf→UIWnd`、`std::ios_base→UIWnd`），每条带 `reason`。

**代码侧**：`emit_cpp` 的 fwd 声明与 `emit_headers` 的方法声明都改成遍历 `type_aliases()`；另外 `emit_cpp.py:1308` 的第三处同型替换（skip 名单分支）也一并迁入，避免「改一漏一」。

### 两态对照（读表 vs 原硬编码）

```
读表（本卡）: codegen rc=0, cpp=234, files=1000, tree_sha 12b3888a9e56522dfd8d83fbf8a96cabd43f2bbce93051ea427c14cf097ab447
原硬编码    : codegen rc=0, cpp=234, files=1000, tree_sha 12b3888a9e56522dfd8d83fbf8a96cabd43f2bbce93051ea427c14cf097ab447
```

（原硬编码版的 `tree_sha` 取自 A 两态对照里的 `删除（本卡）` 那次运行——它同时是 A 的「删打印」状态与 B 的「原硬编码」状态，同一注解状态、同一 cpp 数。）

**硬编码残留 grep**（代码行，注释不算）：

```bash
$ grep -rn "GetProperCurAction\|'stdiobuf'\|\"stdiobuf\"\|std::ios_base" pipeline/gen/stages/*.py
# 仅剩注释行：emit_cpp.py:1038/1231、emit_headers.py:3851（说明迁移去向）
```

## C. 门禁与边界

```bash
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 22 frozen(advisory), 112 warnings — PASS
```

- **未动** `data/annotations/**`（A/B 均只改管线代码与新增 `pipeline/gen/hardcode_policies.{json,py}`）。
- **未跑** `match`（读数归 lead）；`codegen all --skip-probe` 各跑两次，均 rc=0。
- 写域只在 `pipeline/gen/**`、`pipeline/ida/apply_annotations.py`、本 doc。
- 新增策略表不是「名字→值」倾倒场：键是规则（`pmf_address_to_int_param`）与类型映射（type_aliases），每条带 `reason`/`evidence`；无证据的条目不允许入表。

## D. 产物 sha256 / 行数

```
8db9db7d6ca97578a29dc5763b1149700b6d868e60cc5946dcbfcc582ad334ba    26  pipeline/gen/hardcode_policies.json
d6f17e0a49d7ae43d9177713ce8c9478a746cb3e230682042e1a48840cb669be    30  pipeline/gen/hardcode_policies.py
a4dc22fc2175a2bf66ba566947f708f4ac33a8f0ae0804cd346bd4a4797d6f02  1557  pipeline/gen/stages/emit_cpp.py
e8c52257c71d9e3dfb73bf935e59ee865c3e85a3c117ecc55766b4bbdb05c09f  5896  pipeline/gen/stages/emit_headers.py
ceae1a308092c019854a185e4d17f1d7688cddb2be6fafada8b236e946f104db  4246  pipeline/ida/apply_annotations.py
```

本 doc 自身的 sha 在提交 thread 里贴（避免自引用不一致）。

### D.1 `hardcode_policies.json` 字段语义（新数据面，加条目要审）

| 字段 | 含义 | 谁消费 | 加新条目需要的证据 |
|---|---|---|---|
| `rule` | 规则 ID（如 `pmf_address_to_int_param`），代码按它选判定函数；**不是名字白名单** | `pipeline/gen/hardcode_policies.py` → `emit_cpp`/`emit_headers` | 说明「为什么需要这条规则」的机制描述（哪类实参/形参组合会产错码） |
| `condition` | 触发条件（人读文本，与代码判定一一对应） | 人读 + 评审 | 至少一个真实 VA/类/注解产物触发的例子 |
| `reason` | 机制原因（为什么必须 cast/别名） | 人读 + 评审 | 原始源码证据或二进制证据（如 decomp 里的显式 cast、PDB 类型） |
| `evidence` | 可回溯指针（文件路径/行号/命令） | 复验者 | 复现命令或文件:行号；无证据的条目一律不入表 |
| `type_aliases[].from/to` | 伪类型→真类型映射（仅类型层，不绑具体调用点） | `emit_cpp` fwd + `emit_headers` 声明 | 两边都无该伪类的证明（注解/PDB 均无）+ 真类型来源 |

### D.2 迁移后硬编码残留 grep（原文）

```bash
$ grep -rn "GetProperCurAction\|stdiobuf\|ios_base" pipeline --include='*.py'
pipeline/gen/stages/emit_cpp.py:1239:            #   （原写死 stdiobuf；emit_headers 声明侧同表）。
pipeline/gen/stages/emit_cpp.py:1302:    # #212 删掉 skip/declaration_only 副本后，这些 decomp 名（sub_*/stdiobuf 族）
pipeline/gen/stages/emit_headers.py:3851:            #   （原写死 stdiobuf / std::ios_base；emit_cpp fwd 侧同表）。
pipeline/ida/master_pipeline.py:141:    # Concurrency/NtTib/stdiobuf misidentifications outweigh D3D type availability.
```

四行全是**注释**（说明迁移去向/历史），无代码读取；`master_pipeline.py` 的注释在写域外，仅历史说明，未改。
