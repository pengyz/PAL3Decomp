# `audit_attribution_evidence.py` 复活：`vtables` 形状兼容（#315）

## 0. 现象与最小复现

```bash
cd /home/peng/workspace/PAL3Decomp
python3 tools/audit_attribution_evidence.py
```

修复前：

```
File ".../tools/audit_attribution_evidence.py", line 230, in main
    ev = vtable_evidence(ida)
File ".../tools/audit_attribution_evidence.py", line 77, in vtable_evidence
    for vt in ((v or {}).get('vtables') or []):
AttributeError: 'list' object has no attribute 'get'
```

根因：`asm/pal3/ida_structs.json` 里条目有三种历史形态——`v` 本身就是 **vtable list**、`v['vtables']` 是 list、`v['vtables']` 是 dict；旧代码一律按 dict `.get('vtables')` 读。

## 1. 修复

`tools/audit_attribution_evidence.py`：

- 新增 `_vt_list(v)`：`v` 为 list ⇒ 当 vtable 列表；`v` 为 dict ⇒ 取 `vtables`，list/dict 取值；缺失 ⇒ `[]`。
- 新增 `_methods_of(v)`：`methods` 只在 dict 形态取，list 形态返回空。
- `vtable_evidence` / `vtable_addr_to_class` / `current_attribution` / `ctor_evidence` 全部改走这两个单点。
- `main` 输出新增一行载体/槽/候选计数；新增 `--strict`（有 contradiction 时 exit 1），**默认 exit 0**（符合卡面「全库跑通」；矛盾仍逐条打印）。

## 2. 全库读数（2026-12-02 21:55 现场）

```bash
python3 tools/audit_attribution_evidence.py
```

```
载体: vtable 138 张 / 槽 930 个 · 候选(有 vtable 证据的函数) 503 · 现有归属 3547 个函数
...
小结: consistent 485 · **contradiction 12** · 无 vtable 证据 3050
```

`EXIT=0`。12 条 contradiction 均为「可证告警」：现归类与 vtable 槽 owner 在祖先链上不相交（示例 `0x43AB00` 现归 UICaption、证据 UIScenePanel；`0x44AB40` 现归 ArraySlots、证据 PalScriptWaitObj）。本卡不裁决归属，只交读数。

## 3. 回归测试

`tools/test_audit_attribution_evidence.py` 三份 fixture：

1. `vtables` 是 list（含 `slots`，槽带/不带 `from`）；
2. `vtables` 是 dict（旧形）；
3. `vtables` 缺失、且条目本身是 list。

```bash
python3 -m pytest tools/test_audit_attribution_evidence.py -q
# 3 passed
```

## 4. 后续归属战役用法

```bash
python3 tools/audit_attribution_evidence.py --json > /tmp/attr_audit.json   # 全量明细
python3 tools/audit_attribution_evidence.py --strict                        # CI 门禁用（有矛盾即失败）
# --ctor --session <id>：追加 ctor/dtor 的 vptr 存储证据（需 MCP，默认不开）
```

contradiction 只作人工线索：先查 `from` 是否继承来源、再查 IDB vtable 是否陈旧；本工具不自动改归属。

## 5. 边界

- 只改 `tools/audit_attribution_evidence.py`、新增 `tools/test_audit_attribution_evidence.py` 与本 doc。
- 未改 `data/annotations/`，未跑 codegen/probe/match。
