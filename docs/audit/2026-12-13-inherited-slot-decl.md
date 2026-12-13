# 继承槽重复声明：派生类不为继承槽发 virtual（#717/#719）

## 0. 结论

派生类不再为「继承槽」发 `virtual` 声明：槽在派生类 `methods` 无条目时靠基类声明，链接侧不再出现 `?HideAll@Derived@@UAEXXZ` 这类假符号。实测 `link_probe` 未解析 **665→504（−161）**，`S2 231/231`、`check 0 new`、`L1 536→536`。

## 1. 病灶

`pipeline/gen/stages/emit_headers.py` 的 vtable 槽名映射（`_mapped_slot_row`）在派生类自身无槽行时按「同 VA 已有名字」兜底回填，于是每个派生类头都补一条 `virtual void HideAll();`，而源文件只有基类一处定义 ⇒ 每个派生类各产生一个未解析 mangled 名。

## 2. 规则（lead 三段口径）

| 条件 | 行为 |
|---|---|
| 本类 `methods` 为空 | 保留兜底（无法区分继承/缺失） |
| 本类 `methods` 含该槽地址 | 发 `virtual` 声明（自有实现） |
| 本类 `methods` 非空但不含该地址 | **跳过**，靠基类声明 |

实现：`pipeline/gen/stages/emit_headers.py` 新增 `_should_skip_inherited_slot(has_methods, slot_addr, method_addrs)`（:79），在 vtable 方法发射循环调用（:3778）；env `PAL3_DISABLE_INHERIT_SLOT_SKIP=1` 回退。

## 3. 生成头抽样（2026-12-13 17:3x 构建）

| 类 | 继承槽声明 | 说明 |
|---|---|---|
| `UIWnd` | 仍发（7 条 virtual，含 `ShowClipped@0x445E70`、`HideAll@0x445C10`） | 基类自有定义 |
| `UIFrameWnd` | 无 `HideAll`/`ShowClipped` 声明 | 继承槽，靠 `UIWnd` |
| `UIFrameContainer` | 有 `HideAll@0x442420` | **修正卡面**：`methods` 含 `0x00442420`，是自有实现而非继承 |
| `UIPanel` | 无 | 继承槽 |
| `CCBPanelSlot` | 无 | 继承槽 |

## 4. 单测

`tests/test_inherit_slot_skip.py` 4 passed：空 methods 保留、含槽发、非空不含跳过、env 回退。

## 5. 读数

| 项 | 值 | 来源 |
|---|---|---|
| S2 | 231/231 ok | `/tmp/cg717.log:333` |
| unresolved | 665→504（−161） | `/tmp/lp717.log:7` |
| check | 0 new errors, 8 warnings — PASS | `/tmp/check717.log:92` |
| L1 | 536→536（semantic 47） | `/tmp/match717.log:268-269` |
| population | 3485/3866 | 同上 |

## 6. 边界与回退

- 只降「派生类声明」造成的假符号；基类无定义体的族（`UIFrameWnd::HideAll` 等）仍以基类名未解析，属 annotation 面（见 #714 负结果）。
- 回退：`PAL3_DISABLE_INHERIT_SLOT_SKIP=1`；或 `git checkout pipeline/gen/stages/emit_headers.py`。
