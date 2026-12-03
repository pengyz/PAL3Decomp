# #390 命名规则落地：N26 / N27 / N28

> 2026-12-04 · 承宇 · 规则来源：`docs/knowledge/naming_rules.md`（#388 验收稿）
> 改动：`pipeline/check_annotations.py`（新增 `naming_rule_checks()` 与主流程接线）、`tests/test_naming_rules.py`（6 条）。**不改注解、不改 schema。**

## 1 三条规则

| 规则 | 级别 | 判据（正则/条件） | 退出码影响 |
|---|---|---|---|
| **N26** | **硬错** | `^~[A-Za-z_]\w*_\d+$`：析构器名带尺寸/地址序号后缀（`~Cls_n`） | 命中即 `ERROR:`，计入 new errors ⇒ **FAIL / exit 1**（受基线冻结机制约束：存量若已在 `check_baseline_errors.json` 则 FROZEN） |
| **N27** | advisory | `(^|_)(todo|unknown)(_|$)`、`^slot_\d+$`、`^sub_[0-9A-Fa-f]{6,}$` | 只进 `warnings`，尾部 `N warnings` 变化，**exit 0** |
| **N28** | advisory | `_[0-9A-Fa-f]{3,}$` 且 `name_note`/`source` 不含该 hex、也不含 `地址/VA/addr/0x` | 只进 `warnings`，**exit 0** |

- N26 与 §1.2/§1.4 对齐：dtor 必须 `~Cls` + `flags:["dtor"]` + `product_of`；尺寸/地址序号后缀一律不许。
- N27/N28 覆盖 `methods` 与 `known_members` 两侧（同一条目只算各自规则；`_todo_006` 会同时命中 N27 与 N28，属预期双计数，口径见 §3）。
- 扫描面：`data/annotations/structs/*.json`，不读 decomp、不读二进制（与 N12 一致，纯注解判定）。

## 2 开关（回退方式）

- `PAL3_CHECK_N26=0`：关闭 N26；`PAL3_CHECK_N27=0`：关闭 N27；`PAL3_CHECK_N28=0`：关闭 N28。默认全开。
- 三条全关时 `naming_rule_checks()` 直接返回空，主流程零开销。
- 回退最小面：删主流程 `naming_rule_checks(...)` 那 6 行接线即可恢复到 #390 前行为（规则函数可留作单测）。

## 3 on-tree 读数（2026-12-04 06:2x，未改任何注解）

```
$ python3 pipeline/check_annotations.py | tail -1
0 new errors + 18 frozen(advisory), 493 warnings — PASS
```

> 提交时（06:20）同一命令为 `586 warnings`；06:23 重验为 `493 warnings`。差异来自并发卡在 06:20 前后瞬时引入的一条 `REF:UIPushButton:0x50` 新错及其关联告警（现树已自然消失），**与 N26–N28 无关**；N26 盘上命中两轮均为 0。

- **N26 盘上命中：0 条**（`~Cls_n` 已被 #387 收口）。
- N27 盘上：**111 条**（聚合为 1 行 WARN，例：`ARC_RoleAtt:0x6 _todo_006`、`CUtil:0x00523b90 sub_523B90`、`UICursor:0x00541dd9 _todo_1DD9`）。
- N28 盘上：**464 条**（聚合为 1 行 WARN，例：`OnMessage_b950` 无 name_note/source 依据；`m_nTodo_160` 有 `source: ida:0x160 访问` 则放行）。
- 为了不让 573 条逐条 WARN 刷屏，主流程把 N27/N28 **各聚合成一行**（含总数与前 5 例）；单测直接调 `naming_rule_checks()` 拿逐条列表，判据不受聚合影响。

## 4 单测

`pytest -q tests/test_naming_rules.py` → **6 passed**：

1. N26 放行：`~Foo`（dtor+product_of）+ `Update_4510`（带依据）；
2. N26 拦截：`~Bar_1234` 命中 1 条 N26；
3. N27：`slot_3`/`sub_523B90`/`_todo_1DD9` 命中；`m_pData`/`Update_4510` 放行；
4. N28：`OnMessage_b950` 无依据→warn；`Update_4510`（note 含 VA 4510）与 `m_nTodo_160`（source 含 0x160）放行；
5. 三开关全关→三项全空；
6. 只关 N26→N27/N28 仍生效。

## 5 复现命令

```bash
python3 -m pytest -q tests/test_naming_rules.py
python3 pipeline/check_annotations.py | tail -1
# 只测某条：PAL3_CHECK_N26=0 PAL3_CHECK_N27=0 python3 pipeline/check_annotations.py | grep -c '^WARN: N28'
```

## 6 边界

- 不改 `data/annotations/**`、不改 `annotation_schema.json`；N27/N28 的存量清理按其归属卡分批做（N27 存量在 #388 §1.3 过渡条款内）。
- N26 的「存量冻结」依赖 `data/status/check_baseline_errors.json`；当前命中 0，故无冻结项。
- 本卡未跑 `codegen`/`probe`/`match`（纯 check 规则，读写域仅 check + tests + 本 doc）。
