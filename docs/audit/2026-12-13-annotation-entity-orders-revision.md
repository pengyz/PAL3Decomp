# #723 工单修订：#726 实测推翻「plan 族可执行」判定

## 改动要点

`#723` 工单把 280 条标为「271 可执行」，其中 `global.sub 134` 归入「补 plan 声明」。
`#726` 实测（2026-12-13 21:1x）证明该路径**不存在**：

- `pipeline/gen/stages/collect.py:292`：`name.startswith('sub_')` 直接 `continue`，`sub_*` 永不发射；
- `pipeline/gen/data.py:81`：`entity_decisions` 只被读来判定 `exclude`；
- `pipeline/ida/export_full.py:516`：同一份 plan 只用于 `skip_addrs`。

⇒ 给 `sub_XXXX` 补一行 plan **不会**产生定义、也不会改变 `unresolved`。

## 修订后的账

| 族 | 原判 | 修订后 | 依据 |
|---|---|---|---|
| `data.string 146`（160 站点） | 可执行 | **可执行**（`#726` 落地 30 条 globals 已验） | `globals.json` 2505→2535 |
| `global.sub 134`（158 站点） | 可执行 | **机制待建（blocked: mechanism_absent）** | 上面三处原文 |
| 不可落 9 | 不可落 | 不变 | 无唯一镜像 VA |

## 后续

`global.sub` 的真出路不是补 plan，而是**身份定谳**：`#727` 已证明 39 条 reloc 真残差里 24 条是 dtor、13 条是 vtable 归属/边界 —— 定谳后 decomp 会用真名，`?sub_...` 引用自消。
