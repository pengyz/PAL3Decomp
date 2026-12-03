# 删除 product_of（Human 裁 C，2026-12-03）

## 决策

Human 对「`product_of` / `role` 是否第一性可删」的裁定：**C** —— 删 `product_of`，保留 `role`，
并把 `role` 登记为 `check_annotations` 的**唯一非生成字段例外**。

## 字段定义（回顾）

- `role`：该二进制入口的编译产物角色（`complete_dtor` / `scalar_deleting_dtor` / `adjustor_thunk`）。
- `product_of`：该入口对应的「同一源码函数的另一个产物」地址（删除式 → 完全形）。

## 证据（删除前实查）

- `role` 消费者：`pipeline/check_annotations.py` 的 N22 门（`_comp_addrs` 收集 `kind=complete_dtor`）。
- `product_of` 消费者：**零**（`grep -rn product_of --include=*.py pipeline tools` 只命中
  `tools/sot/generate.py:215` 的一个字符串字面量 `"product_of"`，不读注解字段）。

## 执行

- 删除 40 个 `data/annotations/structs/*.json` 中的 52 个 `product_of` 键（行级删除，保留原 1 空格缩进格式）。
- `pipeline/check_annotations.py`：`RETIRED_HARD_FIELDS = ('declaration_only', 'product_of')`
  —— 重新引入即硬错，防复活。
- `role` 原样保留（36 `complete_dtor` / 17 `scalar_deleting_dtor` / 7 `adjustor_thunk`）。

## 读数

```
$ python3 pipeline/cli.py check
0 new errors + 19 frozen(advisory), 146 warnings — PASS
WARN: N22[dtor对偶闭环]: N22a 完全形缺失/误名 27 + N22b 裸claim 11
```

- 错误面：无变化（0 new）。
- warning 计数 110 → 146，**差异尚未归因**；WARN 行分类为 `name_drift 91 / functions 11 / N20a 4 / REF 1 / N22 1 / N16 1 / N15 1 / CXX_GATE 1`，
  与删除 `product_of` 无直接对应关系，待与并发改动（#351/#353/#354）逐项对账后再下结论。

## 后续

- N22 门若需要「产物对」关系，可从二进制重建（删除式 `call@3` → 完全形），不再落注解。
