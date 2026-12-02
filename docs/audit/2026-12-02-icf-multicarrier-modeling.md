# ICF 折叠载体建模方案（同址多方法名）

任务 #276。只出方案，不落地（写域仅本文件）。

## 1. 门禁判定源码位置

`tools/cxx_gate.py` 的 `collect_violations()`，same_addr 门在 **`tools/cxx_gate.py:49-54`**：

```python
47    for a, es in by_addr.items():
48        if len(es) > 1:
49            _es_struct = [x for x in es if x.get('src') != 'functions']
50            if len(_es_struct) >= 2:
51                v.add('same_addr:0x%X:%s' % (a, '|'.join(sorted(x['name'] for x in _es_struct))))
```

判定条件：**同一地址在 `structs/*.json` 的 methods 里出现 ≥2 个条目**（`entries` 由 `load_entries()` 从各 struct 的 `methods` 收集，每条含 `addr/class/name/sig`），与类名、签名、是否 thunk 都无关；`functions.json` 条目（`src='functions'`）不参与（`:101-104` 的执法域收缩注释）。所以 `0x524970` 只要在 `CCBRoleState` 和 `gbBinkVideo` 各有一个条目就报 `same_addr:0x524970:Render|Render`——我在 #274 实测过，唯一新错就是这一行。

## 2. 三形态分类与注解表达

| 形态 | 判据（机器码） | 例 | 现注解表达 | 建议字段 |
|---|---|---|---|---|
| 共享体 thunk | 入口 `E9 rel32`，目标=共享实现 | `0x524970`：`e9 7b 94 f1 ff` → `jmp 0x43ddf0` | 无（现只在 CCBRoleState 有条目） | `icf_carrier:{form:"shared_body_thunk", of:"0x0043ddf0"}` |
| adjustor thunk | `sub ecx,imm8` + `E9 rel32` | `0x4506c0`：`83 e9 48 e9 a8 fc ff ff` → `jmp 0x450370` | `product_of` + `role`（dtor 族在用） | `icf_carrier:{form:"adjustor_thunk", of:"0x00450370", adjust:72}`（或复用 product_of+role，二选一，方案推荐显式 icf_carrier） |
| 真同址多实现（ICF 同体折叠） | 同址只有一个体；多类指向它，体无跳转 | `0x445b90`（UIWnd::Create）、`0x43de40`（UIListBox::HideAll） | 无 | `icf_carrier:{form:"identical_body", of:"<canonical owner VA>"}` |

要点：`icf_carrier.of` 指向**唯一 canonical 载体**，`form` 与实际机器码形态互证；不新增 codegen 名字特例，gate 只做「声明+形态一致」的结构性放行，字节鉴证由单独工具（或 check 新增 C 项）做。

## 3. schema 最小改动草案

`data/annotations/annotation_schema.json`（methods 条目）新增一个**可选**属性，不设默认、不加必填：

```json
"icf_carrier": {
  "type": "object",
  "required": ["form", "of"],
  "properties": {
    "form": {"enum": ["shared_body_thunk", "adjustor_thunk", "identical_body"]},
    "of": {"type": "string", "pattern": "^0x[0-9a-fA-F]{6,8}$"},
    "adjust": {"type": "integer"}
  }
}
```

不需要改 `sig_model`、不需要改 `vtables` 结构；`product_of` 保留给 dtor 产物族，两者不混用。

## 4. gate 最小 diff 草案（`tools/cxx_gate.py`）

```diff
@@ collect_violations
     for a, es in by_addr.items():
         if len(es) > 1:
             _es_struct = [x for x in es if x.get('src') != 'functions']
-            if len(_es_struct) >= 2:
-                v.add('same_addr:0x%X:%s' % (a, '|'.join(sorted(x['name'] for x in _es_struct))))
+            _carriers = [x for x in _es_struct if (x.get('icf_carrier') or {}).get('of')]
+            # ICF 豁免：本址所有 structs 条目都声明 icf_carrier 且 of 收敛到同一 canonical 地址
+            _ofs = {str((x.get('icf_carrier') or {}).get('of')).lower() for x in _carriers}
+            if len(_es_struct) >= 2 and not (len(_carriers) == len(_es_struct) and len(_ofs) == 1):
+                v.add('same_addr:0x%X:%s' % (a, '|'.join(sorted(x['name'] for x in _es_struct))))
```

`load_entries()` 需把 `icf_carrier` 一并带进 entry（`:60-70` 附近，`e={'addr':addr,'class':cls,'name':...,'sig':...,'icf_carrier':m.get('icf_carrier')}`）。放行条件刻意收紧：必须**同址所有条目都声明**且 `of` 唯一；半声明=照旧报红。

字节鉴证（不入 gate，做成 check 的一条 advisory 或独立工具）：`shared_body_thunk` 要求 `original/PAL3.exe` 在该 VA 前 5 字节是 `E9` 且 rel32 目标==`of`；`adjustor_thunk` 要求 `83 E9 imm8 E9 rel32` 且目标==`of`；`identical_body` 只要求 `of` 是本址本身或同址条目的 canonical 名（无跳转）。

## 5. 8 条 C7 的消除推演（#274 现场）

| # | 类:地址 | 走哪条路 | 落地后 C7 | 说明 |
|---|---|---|---|---|
| 1 | CCBPanelSlot:`0x445b90` | 中间类 bases 链 | **消**（继承免检） | 需要新写域建中间类；icf 不能替代（bases_note 判真继承） |
| 2 | CCBPanelSlot:`0x445d10` | 同上 | **消** | 同上 |
| 3 | RenderTarget:`0x445b90` | `icf_carrier:identical_body`（of=UIWnd 的 canonical 条目） | **消**（加条目后 same_addr 豁免） | bases_note 判 ICF 旁系非继承；与 #1 相反，必须以 note 为准 |
| 4 | RenderTarget:`0x445e70` | 同上 | **消** | 同上 |
| 5 | gbBinkVideo:`0x445b90` | 同上 | **消** | 同上 |
| 6 | gbBinkVideo:`0x445e70` | 同上 | **消** | 同上 |
| 7 | gbBinkVideo:`0x43de40` | `icf_carrier:identical_body`（of=UIListBox::HideAll） | **消** | 体 `push esi;…` 无跳转，同体折叠 |
| 8 | gbBinkVideo:`0x524970` | `icf_carrier:shared_body_thunk`（of=`0x43ddf0`） | **消** | 体 `E9` 跳 `UIListBox::Render` |

**推演结果：8 条里 6 条可由 `icf_carrier` 消掉（#3–#8），2 条（#1/#2）仍消不掉**——它们是经未建档中间类的真继承，只能走中间类建模；若强行用 `identical_body` 会把继承关系冒领成 ICF，违反 #274 的 bases_note 约束。

## 6. 边界

- 本卡只出方案，未改 schema、未改 gate、未改注解、未跑 pipeline。
- 方案对 #274 的 8 条是「新增字段后可消 6 条」；真正落地需另开写域 `data/annotations/annotation_schema.json`、`tools/cxx_gate.py`、三个 struct 文件。
