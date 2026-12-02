# 删除优先审计：逐条判「补偿形态是否还成立」（#306）

日期：2026-12-02　范围：`pipeline/gen/` 下仍可见的写死特化　写域：`pipeline/gen/` + `data/annotations/hardcode_policies.json` + 本文档

## 0. 判据（按 Human 2026-12-02 纠正）

是否删除一条特化，看它补偿的**二进制 / Hex-Rays 事实**是否仍成立，不看「删掉后树变不变」。
`tree_sha` 只作确认（删掉不变 ≠ 可以删；删掉变 = 它仍在生效，绝不能删）。

每条的判定顺序：
1. 读代码：它把什么形态改成什么形态；
2. 回语料/汇编：这个形态还出现吗（A 级：指令/类型；B 级：语料计数）；
3. 分类：**类型系统/语法/编译器产物必须建模**（保留）｜**前提已消失**（删）｜**判据不足**（保留并挂账）。

## 1. 逐条结论

| 站点 | 补偿的形态 | 判定 | 动作 |
|---|---|---|---|
| `stage5_fixup.py:460` Win32 `ShowWindow` 补 `::` | decomp 有 18 处裸两参 `ShowWindow(g_hMainWnd,4)`；类内 `UIWnd::ShowWindow(int)` 会遮蔽 Win32 API | 必须建模（C++ 名字查找/隐式 this） | **保留** |
| `stage5_fixup.py:757 _PTR_RETURN_FUNCS` | 返回指针的 Win32/CRT 调用，返回值放进指针位 | 逐名核语料 | **删 8 个 / 留 4 个**（见 §2） |
| `hardcode_policies.json` `declared_char_ptr_arg`（NewTexture/SetLibFolder） | Hex-Rays 对 `const char*` 形参省略实参 cast | 删掉后树变（`3d0c9b11…` → `2816ed91…`，994 文件）⇒ 仍在生效 | **保留** |
| `hardcode_policies.json` `type_aliases`（stdiobuf / std::ios_base→UIWnd） | Hex-Rays 对 fp 铸造桩产出的伪类型名，真类型 UIWnd | 删掉后全树崩：C2501/C2061/C2143 各 149 条（合计 1391 错）⇒ 正在压制伪类型 | **保留** |
| `call_arg_casts` `pmf_address_to_int_param` | decomp 有 `(int)Class::Method` 441 处，也存在裸 `Class::Method` 实参 | 形参 int 时 MSVC6 需显式 cast | **保留** |
| `stage4_substitution.py` `_PTR_DISGUISE_STRIDE4` | `data/status/ptr_disguise_stride4.json` 单条：`UIPushButton::CreateWithTextures` 的 `m_texarray` 以步长 4 的双写伪造 `gbTexture*[]`（objdump `0x44086a/0x4408bd/0x4408ce/0x4408f4` 原文） | 二进制实证（A 级） | **保留（数据驱动）** |
| `reattrib.py` `ROUTED_BATCH0_NAMES / EXCLUDED` | 重归属路由的名字名单，每条以「零裸调用」承诺存在 | 名单本身已数据化、有逐条证据 | **保留（名单）** |
| `ast_transform.py` `allowlist_cross_class`（曾含 0x00445D10） | 曾给「跨类方法身份」开豁免 | 已在 #252 删除（当前 `grep 0x00445D10` 0 命中） | **无动作/无实验对象** |
| `collect/stages` 类→模块映射 | 卡面假设仍有「类名→模块」写死表 | `grep -rn 'CLASS_MODULE\|_MODULE_\|class.*module' pipeline/gen` 0 命中 | **不存在，无实验对象** |

## 2. 唯一执行的删除：`_PTR_RETURN_FUNCS` 的 8 个零出现名

语料计数（`grep -rho '<name>(' asm/pal3/decomp | wc -l`）：

| 名 | 次数 | 处理 |
|---|---|---|
| `operator new(` | 413 | 留 |
| `GetDlgItem(` | 543 | 留 |
| `malloc(` | 22 | 留 |
| `calloc(` | 3 | 留 |
| `realloc(` | 0 | 删 |
| `LocalAlloc(` | 0 | 删 |
| `GlobalAlloc(` | 0 | 删 |
| `HeapAlloc(` | 0 | 删 |
| `LoadIcon(` | 0 | 删 |
| `LoadCursor(` | 0 | 删 |
| `LoadBitmap(` | 0 | 删 |
| `LoadMenu(` | 0 | 删 |

判据：这 8 个名在语料里没有任何「返回值进指针位」的站点 ⇒ 补偿对象不存在。语料 0 出现是**否证式**判据（不是「树没变所以删」）。
确认：`tree_sha` `3d0c9b1147315edf7b9055cddf4841cba5eee5acae4d9444eee8bf16caa0072a`（994 文件）改前=改后；`check_annotations` `0 new errors + 19 frozen(advisory), 110 warnings — PASS`；`probe_census` 229/168/61/501。

## 3. 删除试验（只作确认，不作判据）

| 试验 | 结果 | 说明 |
|---|---|---|
| 删 `declared_char_ptr_arg`（NewTexture/SetLibFolder） | 树变 `2816ed91…`（994 文件） | 说明仍有未加 cast 的站点；我先前只按 decomp 文本 grep（全部已带 cast）**低估了**多行/限定调用形——此条我判错过一次，已纠正为保留 |
| 删 `type_aliases` | 1391 错（C2501 ×149、C2061 ×149、C2143 ×149、C2182、C2065） | 伪类型名立刻外溢 ⇒ 别名是**活的压制** |
| 删 8 个 ptr-return 名 | 树不变 | 与语料计数一致 |

### 3.1 单列阻断（不是本卡能修）

删 `declared_char_ptr_arg` 的两次试验中，`codegen` 有一次在 `emit_headers` 触发：

`flat header /home/peng/workspace/PAL3Decomp/pal3/src/Misc/UIButton_UIBUTTON_STATE.h exists but has no enum UIBUTTON_STATE`

现场：`data/annotations/structs/UIButton_UIBUTTON_STATE.json`（tracked 壳类，`binary_size=4`、只有 `_tail_000`，note 自称「Nested struct from UIButton::UIBUTTON_STATE」）；`UIButton.json` 的 `nested_types.UIBUTTON_STATE` 是 `kind=enum`。
判断：`emit_headers.py:3222-3232` 的「平铺头存在就必须有同名 enum」检查与生成顺序/残留头有关，属**既存脆弱点**，与 `call_arg_casts` 无逻辑关系；本卡不动它，另开卡。

## 4. 复现命令

```
# 语料计数（删哪个、留哪个的依据）
for f in 'operator new(' 'GetDlgItem(' 'malloc(' 'calloc(' 'realloc(' 'LocalAlloc(' 'GlobalAlloc(' 'HeapAlloc(' 'LoadIcon(' 'LoadCursor(' 'LoadBitmap(' 'LoadMenu('; do
  printf '%-16s ' "$f"; grep -rho "$f" asm/pal3/decomp | wc -l
done

# ShowWindow 形态：decomp 裸两参 vs 生成树 ::ShowWindow
grep -rho 'ShowWindow([^;)]*)' asm/pal3/decomp | wc -l      # 18
grep -rho '::ShowWindow(' pal3/src | wc -l                  # 16

# 生成树等价确认
python3 /tmp/tree_sha.py pal3/src                            # 3d0c9b11… 994
python3 pipeline/check_annotations.py | tail -1
```

## 5. 边界

改：`pipeline/gen/stages/stage5_fixup.py`（删 8 个名 + 判据注释一条）。未跑 match、未写 s4；生成树 `3d0c9b11…`（994）与改前一致。

`data/annotations/structs/` 现场有 30+ 个 `M`（Actor/CCBPanelSlot/CPK/RoleSystem 等），**不是本卡**：本卡写域只有 `pipeline/gen/` + `hardcode_policies.json` + 本文档；这些 M 来自 #303（拆骨）并发写。可用 `git log --oneline -1 -- data/annotations/structs/UIFrameWnd.json` 与 #303 thread 交叉核。

## 6. 实验覆盖表（两段式判据：机制判定为主，树 sha 只作确认）

| 对象 | 机制判定（补偿形态是否成立） | 删除实验（确认） | 结论 |
|---|---|---|---|
| `_PTR_RETURN_FUNCS` 8 个零出现名 | 语料 0 处，形态不存在 | 删后树不变（`3d0c9b11…`） | **永久删** |
| `_PTR_RETURN_FUNCS` 4 个保留名（operator new/GetDlgItem/malloc/calloc） | 语料 413/543/22/3 处「返回值进指针位」 | **删 4 名 → 树变 `70043aa4…`，192 文件不同** | **保留**（活补偿） |
| `_PTR_DISGUISE_STRIDE4` 数据置空 | 二进制 A 级步长 4 双写证据成立（objdump `0x44086a…`）；但当前树无触发站点 | 置空 → 树不变（`3d0c9b11…`，仅 manifest） | **保留数据**：可空但会丢唯一 A 级证据；不是「死规则」而是「当前未触发」 |
| `::ShowWindow` 限定 | decomp 18 处裸两参，成员遮蔽成立 | 关闭 → 树变 `b0aa482a…`，7 文件不同（PAL3.cpp/CCBStage.cpp 等） | **保留**（活语法补偿） |
| `reattrib.py:44/61` 名单 | G5 路由：名单名字不在即拒绝重归属（源码 `:163-165`），删除会静默丢 17 条路由 | **实验无效**：清空表后 `codegen` 在 clean 阶段 `OSError: Directory not empty: 'Misc'`（并发/残留），非路由报错；未取得可信读数 | **保留**；实验列为不可用（见 §3.1） |
| `pmf_address_to_int_param` | decomp 仍有裸 pmf 实参形（如 `CCBStage::ProcTurnToRole,`）与 441 处 `(int)Class::Method` 对照；形参 int 时 MSVC6 必须显式 cast | 删该规则 → 树不变（当前无触发站点） | **保留**：形态在语料中成立，规则是预防性补偿，不是死代码 |
| `collect/stages` 类→模块映射 | 不存在 | 无对象 | 无动作 |
| `ast_transform:1344` 跨类放行 | #252 已删（`grep 0x00445D10` 0 命中） | 无对象 | 无动作 |

## 7. 并发事故（单列，不属本卡技术结论）

实验期间（18:00 前后）有另一条 `python3 pipeline/gen/codegen.py all` 在无锁状态下运行（`ps` 实见 pid 2196136），与我方实验的 `clean` 竞争，导致 `pal3/src` 被清到 763/54/4 文件、`OSTree` 出现 `Directory not empty: 'Misc'`。处置：等其结束、`rm -rf pal3/src` 重建，最终树恢复 `3d0c9b1147315edf7b9055cddf4841cba5eee5acae4d9444eee8bf16caa0072a`（994 文件），check 与本卡交付读数一致。
