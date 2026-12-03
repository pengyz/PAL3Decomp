# overlaps_with 退役收口（#359）

## 0. 结论

- `overlaps_with` 从注解面删除并**禁止**：`annotation_schema.json` → `globals_json.banned=['overlaps_with']`，N16 对 globals.json 逐键硬错。
- check 的重叠合法性改为**结构判据**（复用 #357 唯一读点 `pipeline/gen/global_overlap.py::member_at_offset`）三分支：
  1. 命中 owner 成员 ⇒ 合法视图，静默；
  2. 未命中成员 ⇒ `WARN: OVERLAP-VIEW ...（视图待分解）`，不阻断；
  3. 不在任何实例范围 ⇒ 独立对象，静默。
- 数据面：`grep -c '"overlaps_with"' data/annotations/globals.json` = **0**；11 条历史白名单字段已在 #357 删除，本卡再清掉 `source` 文本里的 3 处旧词（只改说明文字，字段/地址不动）。
- 读数不回退：check `0 new errors + 19 frozen(advisory), 492 warnings — PASS`；census `229 / ok180 / sum408`（与 #357 B 态一致）；`tree_sha` 不变 `32c65e6878d241953fc7208795c2269e637c6a1813f558beac7d1adc57dc1df2`。

## 1. 为什么退役

`overlaps_with` 的唯一消费点是 check 的**静默白名单**（命中即 continue），发射层零读取 ⇒ 它既不检测也不分解，只是把「重叠」从报错里藏起来。真正的合法性来自二进制：全局 Y@Ay 落在实例 X 范围内、且 `Ay-Ax` 恰是 S 的成员偏移 ⇒ Y 与 `X.m` 是同一存储的两个视图（可分解、可发射为一份对象）。判据落 `member_at_offset()`，Y 的名字/类型不参与判定。

## 2. 改动点

| 文件 | 改动 |
|---|---|
| `pipeline/check_annotations.py` | 新增模块级 `_overlap_view_warn(alias, owner, off)`；重叠循环未命中分支改 `warnings.append(_overlap_view_warn(...))`；命中/独立分支保持静默（结构判据在 #357 已接线） |
| `data/annotations/annotation_schema.json` | `globals_json.banned=['overlaps_with']`（#357 已加，本卡核验） |
| `data/annotations/globals.json` | 3 处 `source` 文本中的旧词替换为「重叠视图」，`grep -c '"overlaps_with"'`=0；11 条字段本身已在 #357 删除 |
| `tests/test_overlaps_retire.py` | 5 例：globals 无键、schema 禁令、member_at_offset 命中/未命中、WARN 文案格式 |

## 3. 三种情形实测

- 命中成员（合法视图）：`g_apSceneScriptPtrs` 在 `g_ScriptSystemData+0x1010 = m_CmdObjArray0` ⇒ 静默（check 无输出；#357 已把引用分解为该成员）。
- 未命中（视图待分解）：`WARN: OVERLAP-VIEW: g_nRoleSystem_58B38C 落在 g_RoleSystemData 范围内 +0x12c，但 owner 该偏移无成员建模（视图待分解；见 global_overlap.build_overlap_table）`。
- 独立对象：`g_palScript`（0xc10968）不在任何 struct 实例范围（`g_SceneMgr` 非实例）⇒ 静默。

全量 WARN 计数：381 条 OVERLAP-VIEW；非重叠 warning 111 条（与用 HEAD 版 check 同数据跑出的 111 一致）；合计 492。

## 4. 门禁复现

```bash
grep -c '"overlaps_with"' data/annotations/globals.json    # 0
python3 pipeline/check_annotations.py 2>&1 | tail -1        # PASS
python3 pipeline/check_annotations.py 2>&1 | grep -c OVERLAP-VIEW  # 381
python3 -m pytest tests/test_overlaps_retire.py -q          # 5 passed
```

N16 硬错注入验证（已恢复）：向 `globals.json` 任一键注入 `overlaps_with` 后：
`ERROR: N16:globals.0x0056a598 退役字段 overlaps_with 存在(见 annotation_schema.json globals_json.banned)`；恢复后 check PASS、grep=0。

## 5. 边界与遗留

- 本卡只改 check 判据/数据面/schema/测试，不跑 codegen/match，`pal3/src` 未动（tree_sha 不变）。
- 381 条「视图待分解」是真实待办池：每条对应一个全局落在 owner 范围但 owner 偏移未建模；后续按 `global_overlap.build_overlap_table` 表逐批补成员（先补 owner 成员，视图自然静默）。
- 名单之外的 `overlaps_with` 文本若在其它 doc 中出现，不属于注解面（checklist1 只数 globals.json 键形），不处理。
