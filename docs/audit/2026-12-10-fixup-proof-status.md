# fixup 事实标准落地：`proof_status` 字段与 check 可见化

日期：2026-12-10（#650）
定位：把「demo 决定处置」从 doc 口号变成机器可读字段与门禁输出；不改变任何生成结果。

## 1. 四值语义

| 值 | 语义 | 落地要求 |
|---|---|---|
| `idb_gap_demo` | 已用 demo 证明「补 IDB 类型即可，规则可删」 | 必须指向 demo 记录（`demo_ref`） |
| `annotation_demo` | 已用 demo 证明「补注解即可，规则可删」 | 必须指向 demo 记录（`demo_ref`） |
| `keep_unproven` | demo 证明补数据/注解都解决不了，保留 | 必须带 `unproven_reason` + `demo_ref` |
| `unknown` | 尚未做 demo | 不阻断门禁（advisory） |

清单唯一读点：`pipeline/gen/fixups/proof_status.py`；产物 `data/status/fixup_proof_status.json`；
`pipeline/check_annotations.py` 只消费同一模块，不另建计数（防双副本分叉）。

## 2. 迁移映射（现行盘面 115 条）

- `idb_gap_demo` = 3：`_fix_call_arg_casts`、`_fix_639_cleanup`、`_fix_581_overload_and_fnptr`
  （#647 判据：root_cause=`idb_type_gap`；其中 call_arg_casts 的调用侧 allowlist 补 cast 是遮住 IDB 签名缺口，规则可删）。
- `keep_unproven` = 2：`_fix_618_free_artifacts`（VA 编码伪名，无法用注解表达，`unproven_reason` 指向 #648 §1 行4）、
  `_fix_641_cleanup`（CFG 位面文本修，注解表达不了，`unproven_reason` 指向 #648 §1 行3）。
- `unknown` = 110：其余规则（含 #644 通用 110 里未被 #647 判定的部分）。
- 合计 115 = 3 + 2 + 110；`generated_at` 见 json `meta`。

> 说明：`annotation_demo` 当前为 0 条——没有一条规则做过「补注解后规则可删」的 demo，
> 不填占位值；四值合法性仍由单测覆盖。

## 3. 入口约定（以后新增规则必须遵守）

1. `pipeline/gen/fixups/fixups.json` 的每个插件条目必须写 `proof_status`（四值之一）；
   `keep_unproven` 同时写 `unproven_reason` + `demo_ref`。
   `registry.load_config()` 缺字段或非法值 ⇒ `FixupConfigError`（硬错，拒绝加载）。
2. stage5/stage4 里尚未迁入插件的规则：在 `data/status/fixup_full_audit.json` 的对应行写 `proof_status`
   （由 `proof_status.build_rows()` 派生进清单）；不得只写在注释里。
3. `check_annotations.py` 在 PASS/FAIL 前打印 `[FixupProof]`（advisory）：
   `unknown=N / keep_unproven=M / demo_done=K（总 T 条）`，`unknown` 明细截断 20 行；
   **不改变退出码**；`PAL3_DISABLE_PROOF_ADVISORY=1` 可关闭。

## 4. 复现与检查点

```bash
python3 pipeline/gen/fixups/proof_status.py          # 重建 data/status/fixup_proof_status.json
python3 -m pytest tests/test_fixup_proof_status.py -q  # 7 passed
python3 pipeline/cli.py check --no-write             # 尾行 0 new errors, 8 warnings — PASS
```

检查点实测（2026-12-10 15:07）：`check --no-write` 的 `[FixupProof]` 段打印
`unknown=110 / keep_unproven=2 / demo_done=3（总 115 条）`，随后尾行
`0 new errors, 8 warnings — PASS`。

## 5. 边界与未覆盖

- 本卡不跑 `codegen all`（不改生成物）；`unknown` 的 110 条仍是待 demo 债，等各自卡片处理。
- `fixups.json` 的 4 个插件目前全是 `unknown`（它们与 #644 的 115 条 stage5 规则名不同集），
  等对应规则迁入插件时按 §3 补 demo 值。
- 若 `data/status/fixup_full_audit.json` 行数变化，清单与计数同步变化；以 json `meta.generated_at` 为准。
