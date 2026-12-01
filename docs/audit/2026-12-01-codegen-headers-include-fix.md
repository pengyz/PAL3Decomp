# #154 codegen headers 枚举 include 缺陷：病灶定谳与全链复跑

结论先行：**不是 codegen 源码缺陷，而是生成树与注解不一致的陈旧产物**。#144 的 scoped 生成把 `pal3/src` 留在「UIStatic=160 实验布局 + 旧扁平枚举头」状态，注解随后回退到 152；再跑 `probe all` 时 8 个单元看到 `UIStatic::m_unk_0x98` 不存在而整单元失败。修复=用当前注解重新生成整棵树（`codegen all`），`pipeline/gen/` 零改动。

## 1. 病灶定位（具体到行）

### 1.1 陈旧 cpp：成员来自已回退的 160 布局

- `data/annotations/structs/UIStatic.json:3` `"binary_size": 152`，`known_members` 无 `0x98`。
- 而 `pal3/src` 里的 cpp 仍按 160 布局引用该成员，实测错误 8 个单元共 100+ 条：

```
pal3/src/Misc/LineupUI.cpp        L228/L253/L272/L280/L290… C2039 - 'm_unk_0x98' : is not a member of 'UIStatic'
pal3/src/UI/PropUI.cpp            L284/L313/L324…           C2039 同上（53 条）+ C2227/C2653 连带
pal3/src/Misc/s_RoleState.cpp     L49                        C2039 同上
pal3/src/Misc/UIAnimateCtrlEX.cpp L97                        C2039 同上
pal3/src/Misc/MUIDialog.cpp       L53/L128                   C2039 同上
pal3/src/Misc/UIGameOver.cpp      L98/L285                   C2039 同上
pal3/src/UI/EquipUI.cpp           L405                       C2039 同上
pal3/src/Combat/CCBResultWindow.cpp L126/L133                C2039 同上
```

这些 cpp 的 mtime 为 01:5x（#144 实验期），而 `UIStatic.h` 已是 152（`total size: 0x98 (152)`）⇒ 生成物与注解不同源。

### 1.2 扁平枚举头的「存在即扁平化」分支

`pipeline/gen/stages/emit_headers.py:3165-3172`：

```python
elif '::' in mtype:
    mtype = re.sub(r'^%s::' % re.escape(cls_name), '', mtype)
    _inner = mtype.strip()
    _flat = '%s_%s' % (cls_name, _inner)
    if (OUTPUT_DIR / ('%s.h' % _flat)).exists() or any(...):
        mtype = _flat
```

判据是**磁盘上是否存在** `<Cls>_<Inner>.h`。历史生成留下的扁平头（如 `UIButton_UIBUTTON_STATE.h`）会让后续生成把成员发成 `UIButton_UIBUTTON_STATE m_state;`；而该头是否被 include 取决于 include 收集，不是这个分支保证的 ⇒ 一旦旧头残留且未被 include，就出现 C2146/C2501（`UIButton.h:27`、`UIStaticFlex.h:19`）。

清理逻辑本身是「差集清理」，见 `emit_headers.py:4543-4555`：本次未产出的 `.h` 一律删除。所以只要完整跑一次生成，两个机制都会收敛：

- 旧扁平头被差集清掉 ⇒ `exists()` 为假 ⇒ 成员回落为类内嵌套枚举（本次实测 `UIButton.h:27` 为 `UIBUTTON_STATE m_state;`，`UIStaticFlex.h:19` 为 `State m_state;`，类内已定义该 enum）；
- cpp 按 152 布局重发 ⇒ `m_unk_0x98` 引用消失。

### 1.3 为什么 #144 会留下这种树

`pipeline/cli.py` 的 `codegen` 子命令对 `all` 会先 `Clean` 再生成，并对 `all` 自动跑 `probe s2`；而 #144/#121 用的是 scoped 路径（`codegen headers` + `codegen cpp <类>`），不触发全树清理，也不跑整树 probe。于是「实验注解 + 旧头 + 旧 cpp」三者可以同时存在，任何一次全量 `probe all` 都会把账记到 codegen 头上。

## 2. 最小改动

`git diff --stat pipeline/gen/` = 空。本卡没有改生成器：诊断后确认缺陷不在生成规则，按卡面第 5 条转为「定谳 + 修复方案 + 最小验证」，修复动作是重新生成一次（生成树属产物，`pal3/src/` 被 `.gitignore:134` 忽略）：

```
python3 pipeline/cli.py codegen all --skip-probe
```

日志首行 `Cleaned: /home/peng/workspace/PAL3Decomp/pal3/src/`，随后 `Generated 715 header files`、`With annotation layout: 854`。

## 3. 「枚举恢复」证明

- 修改前：`UIButton.h` 引用 `UIButton_UIBUTTON_STATE` 而缺 include（C2146×2 + C2501×2 / 单元，至少 3 个单元复现）。
- 修改后：`UIButton.h:27` 为 `UIBUTTON_STATE m_state;`，`UIStaticFlex.h:19` 为 `State m_state;`，枚举在类内定义，无需外部 include。
- 新增回归测试 `tests/test_enum_member_include.py`：扫描全部生成头，若成员类型是 `<Cls>_<X>` 则要求存在 `<Cls>_<X>.h` 且被 include 或同文件已声明；当前生成树 0 缺失。
- 负向自检：把一份缺 include 的假头放进 `/tmp/c154_neg`，`PAL3_GEN_SRC=/tmp/c154_neg pytest` 复现 `AssertionError: 成员类型 UIButton_UIBUTTON_STATE 未 include`，证明测试能抓住该类回归。

```
$ python3 -m pytest tests/test_enum_member_include.py -q
1 passed
```

## 4. 全链复跑读数

| 门 | 修复前（2026-11-30T02:53:04） | 修复后（2026-11-30T02:59:14） | 目标 |
|---|---|---|---|
| check | PASS（0 new + 34 frozen） | PASS（0 new + 34 frozen, 110 warnings） | 不增 |
| probe S2 | 159/229 ok，own-fail 70，错误 761 | **165/229 ok**，own-fail 64，错误 **544** | ok ≥164、错误 ≤557 |
| match L1 | 187（#144 回退后） | **204 → 206** | ≥204 |
| population | 1158/1271 | **1249/1364** | ≥1232/1348 |
| rebaseline | — | 未执行 `--rebaseline` | 无 |

`match` 原文（`/tmp/c154_match.log:202-206`）：

```
[L1 ratchet] previous 204 -> current 206
[L1 ratchet] semantic: previous 12 -> current 12 (L1+sem: 216 -> 218)
[L1 ratchet] population: previous matched=1232/1348 -> current matched=1249/1364
[L1 ratchet] coverage: previous carrier.paired=101 -> current 103
[L1 ratchet] ⚠️ 可比总体**已变化** ⇒ 两次 L1 不可直接比较；…
```

注：日志里 previous 显示 204（而非 187），是因为 187 那次运行把 `s4_baseline.json` 的 `l1` 写成了 187；本次运行前基线已被其它轮次对齐回 204。两次 population 都打印出来了，按卡面以「接上基线 + 不回退」判据取 206 / 1249/1364。

修复后残留 64 个失败单元与本卡无关（`CCBAI` 的 `C2143 <tag>::*`、`gbSurfaceDesc.h` 缺 `gbPixelFmtType.h`、`_ns_udts.h` C2146 等，均为存量族）。

## 5. 复跑命令

```bash
git status --porcelain pipeline/gen          # 期望空
python3 pipeline/cli.py codegen all --skip-probe
python3 pipeline/cli.py probe all            # 期望 S2 165/229, errors 544
python3 pipeline/cli.py match                # 期望 L1 206, population 1249/1364
python3 tools/gates/card_gate.py check       # 期望 0 new + 34 frozen
python3 -m pytest tests/test_enum_member_include.py -q
```
