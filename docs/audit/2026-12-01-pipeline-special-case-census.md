# 管线里的「按名字特化」脏代码普查（2026-12-01）

> 口径：扫 `pipeline/gen/**` 非测试文件里「把具体项目符号/地址写死在代码路径」的修复；数据表（`collect.py` 的类→目录映射、`PRIMITIVES`/`SYSTEM_TYPES` 类型清单）不列为本类——它们是机制表，但建议后续迁数据层。
> 触发：Human 指出 `_fix_std_xlen_call` 属于「不允许改管线做特化适配」，应按忽略规则走 annotation。该函数已**移除**（`stage5_fixup.py` 的 `_fix_std_xlen_call` 定义与接线都已删）。

## 1. 具体符号/类名写死（4 处）

| # | 位置 | 写死的符号 | 形态 |
|---|---|---|---|
| 1 | `pipeline/gen/stages/emit_cpp.py:924` | `CameraCtrl` | `if cls_name=='CameraCtrl' and '~' in ...`——只对该类 dtor 做特殊发射 |
| 2 | `pipeline/gen/stages/emit_cpp.py:1041` | `GetProperCurAction` + `CCBStage::/CCBRoleState::` | 正则只对这两个限定名做 this 实参剥离 |
| 3 | `pipeline/gen/stages/stage5_fixup.py:406-430` | `ShowWindow` | Win32 `ShowWindow` 被成员遮蔽时补 `::`，只在该名字上生效 |
| 4 | `pipeline/gen/ref_params.py:120` | `Rotate` | 按方法名判断「指针 vs 引用」多载 |

## 2. 具体地址写死（2 处）

| # | 位置 | 写死的地址 | 形态 |
|---|---|---|---|
| 5 | `pipeline/gen/ast_transform.py:1344` | `{'0x00445D10'}` | 未传 allowlist 时的默认允许地址，单点放行 |
| 6 | `pipeline/gen/stages/stage4_substitution.py:1646` | `'0x00440810'` | `_PTR_DISGUISE_STRIDE4` 表项：`(UIPushButton, CreateWithTextures, p_m_rect)` 的指针伪装步长 |

## 3. 机制表但建议迁数据层（非本次修复，先登记）

- `pipeline/gen/stages/emit_headers.py`：`PRIMITIVES`、`SYSTEM_TYPES`、`_ida_known_ff` 白名单（4 处 CamelCase 常量引用）。
- `pipeline/gen/stages/stage5_fixup.py`：`_fix_register_this_alias` 的 Win32 API 名单（`GetDlgItem/GlobalAlloc/HeapAlloc/LoadBitmap/LoadCursor` 等）。
- `pipeline/gen/stages/stage4_substitution.py`：`_fix_member_fn_callbacks` 的 `BOOL/BYTE/DWORD/...` 类型集合。

## 4. 建议的统一机制（annotation 标注驱动）

在 `data/annotations/` 下新增**符号策略**表（按地址登记，不在代码里写名字）：

```json
// data/annotations/symbol_policies.json（示意）
{
  "0x00445d10": {"emit": "suppress", "reason": "CRT helper", "evidence": "..."},
  "0x00440810": {"call_shape": {"drop_args": [], "this_override": "..."}},
  "0x004a1620": {"call_shape": {"drop_args": [0], "elide_if_unresolved": true}}
}
```

- 字段：`emit`（normal/suppress/declaration_only）、`call_shape`（改调用形态）、`type_override`（类型名映射）、`evidence`（证据指针）。
- 消费点集中一处：`pipeline/gen/annotation_view.py` 暴露 `symbol_policy(va)`；`stage5`/`emit_cpp`/`ast_transform` 只查表，不再出现具体类名/地址。
- 迁移顺序：先迁 §2 两处地址 → §1 四处名字 → §3 机制表；每迁一处用「同刻 A/B 树 sha + probe 读数」验证。

## 5. 当前状态

- `_fix_std_xlen_call` 已删（`stage5_fixup.py` 回到 1926 行前的接线）；树上次读数 `ok 163 / 822` 含该修复，删除后需重跑才有效——**当前树读数不代表删后状态**。
- `std::_Xlen` 的正确处理：作为 CRT 忽略符号，走 §4 的 `emit: suppress` 策略（注解按地址登记），管线里不再出现 `_Xlen` 字符串。
