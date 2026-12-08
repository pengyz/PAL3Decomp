# 三条“幻影错归属”vtable 定谳（#567）

日期：2026-12-08  
范围：只读核对 + 1 条表元数据状态修正。写域：`data/annotations/structs/UIScenePanel.json`、本文件。

## 1. 结论

| VA | 所在表 | 槽号 | 表内槽值 | 该 VA 出现表数 | 结论 |
|---|---|---|---|---|---|
| `0x0043DE40` | `0x0056AD20` | 3 | `0x0043DE40` | 27 | **(b) 合法共享/ICF 折叠载体**：`UIListBox` 自表 slot3 使用该实现（`UIFrameWnd` 同槽为 `0x00445C10`，不同）；27 表是 ICF 折叠/继承槽契约，不裁唯一所有者，不改名。 |
| `0x0044E980` | `0x0056B044` | 5 | `0x0044E980` | 1 | **(b) 跨位合法共享**：体操作 `UIEmote` 数据，语义名 `UIEmote::OnVisible`；`scScriptInstance::Update` 是同一实现的共享槽条目（已标 `shared_impl`），不算错归属。 |
| `0x0044DFC0` | `0x0056AFFC` | 6 | `0x0044DFC0` | 1 | **(a) 表元数据错，已落地**：体唯一命中 `UIScenePanel`，但条目曾被标 `rejected`、本类注解未记自有表 `0x56AFFC`（只记了 `0x56B018` 副表）。已把该方法改为 `confirmed` 并补表归属说明；函数名/签名不变。 |

三条均无 (c) 类未决项。

## 2. 多表核对

- `0x0043DE40`：27 张表命中。除 `UITitle_YXXX` 在 slot6 外，其余 26 张均在 slot3；`0x0056AD20`（UIListBox 自表）slot3 即该值。复现命令：
  ```bash
  python3 - <<'PY'
  import json
  d=json.load(open('asm/pal3/vtables.json'))
  va='0x0043de40'
  for v in d['vtables']:
      for i,s in enumerate(v['slots']):
          if s.lower()==va: print(v['addr'],v.get('owner_class'),i)
  PY
  ```
- `0x0044E980`：只在 `0x0056B044` slot5 出现。
- `0x0044DFC0`：只在 `0x0056AFFC` slot6 出现。`asm/pal3/vtables.json` 把该表导成 16 槽，实际前 7 槽属于 UIScenePanel 自有表（第 8 槽起是下一张表，`0x445E70` 重新起始），所以 16 槽不能当作本表长度。

## 3. 反编译体访问 → 归属判定（偏移或槽位）

### 3.1 `0x0043DE40`

`asm/pal3/decomp/JusticeBookUI_HideAll_3DE40_0043de40.json`：

```c
v2 = *(gbRefObject **)(self + 68);   // +0x44
if ( v2 ) { gbRefObject::Release(v2); *(_DWORD *)(self + 68) = 0; }
UIWnd::HideAll((UIWnd *)self);
```

`+0x44` 不是唯一偏移：仓库 95 个类都有 `0x44` 成员，`UIListBox::m_selcolor`（#563 已定纹理指针）与 `UIFrameWnd::m_pbktex` 都是纹理指针，体“Release +0x44 → UIWnd::HideAll”对两者都自洽。归属不靠偏移唯一性，靠槽位：`0x0056AD20`（UIListBox 自表）slot3=`0x0043DE40`；`0x0056ACB8`（UIFrameWnd 自表）slot3=`0x00445C10`，实现不同；`0x00570728`（JusticeBookUI 自表）slot3 也是 `0x0043DE40`。故 `UIListBox` 确实使用该实现，27 表为 ICF 折叠/继承槽契约，不裁唯一语义所有者。

### 3.2 `0x0044E980`

`asm/pal3/decomp/UIEmote_OnVisibleint_0044e980.json`：

```c
if ( !*(_DWORD *)&this->scScriptInstance::_tail_000[56] ) return 0;  // UIEmote 扩展区
if ( this->m_cur ) { if ( this->m_role ) { ... this->m_ani[this->m_cur]... } }
return (void *)UIWnd::Update((UIWnd *)this, a2, v5);
```

`m_cur@0x4c`、`m_role@0x8a4`、`m_loopcount@0x8a8` 全部只在 `UIEmote` 命中；`scScriptInstance` 只有 68B，不能承载 +0x8a4/+0x8a8 访问。故体语义属 `UIEmote::OnVisible`。`scScriptInstance` 的同址条目已有 `"adjudication": "shared_impl"`，是槽位契约条目，不删除。

### 3.3 `0x0044DFC0`

`asm/pal3/decomp/sub_44DFC0_0044dfc0.json` 体全部按 `UIScenePanel *this` 访问：

```c
*((_BYTE *)&this->m_nObjStore + 5) = 0;
LOBYTE(this->m_bLowerMapInitialized) = 0;
this->m_nTodo_2C10 = 1077097267;   // +0x2c10
this->m_nTodo_2C20 = 1077097267;   // +0x2c20
this->m_nLowerMapState = 1077097267;
this->m_nTodo_2CE0 = 1077097267;   // +0x2ce0
```

`+0x2c10/+0x2c20/+0x2ce0` 等只落在 `UIScenePanel` 的 14236B 布局内，`CCBPanelSlot` 仅 476B。函数归属唯一为 `UIScenePanel::OnMessage`。

## 4. 落地改动

`data/annotations/structs/UIScenePanel.json` 的 `methods["0x0044dfc0"]`：

- `"adjudication": "rejected"` → `"confirmed"`；
- 新增 `adjudication_note`：`0x56AFFC slot6=0x44DFC0`；体访问 `+0x2c10/+0x2c20/+0x2ce0` 唯一命中本类；此前 `rejected` 因注解表误记 `0x56B018`，现按 ctor `0x44BA60` 尾 `_disasm_cache.txt:100716 / :100879  c7 06 fc af 56 00  mov DWORD PTR [esi],0x56affc` 确认自有表。

未改函数名；`OnMessage` 是唯一名。

旧名/引用面 grep（改名不适用，仍给出原文）：

```text
pal3/src/Misc/UIScenePanel.cpp:830:int UIScenePanel::OnMessage(int a2, unsigned int wparam, int lparam)
pal3/src/Misc/UIScenePanel.cpp:956:    return this->UIWnd::OnMessage(a2, wparam, lparam);
```

## 5. 窗口读数

| 项 | before | after |
|---|---|---|
| probe `generated_at` | `2026-12-08T08:43:52` | `2026-12-08T08:54:19` |
| S2 单元 | 229 | 229 |
| ok | 209 | **210** |
| fail_own | 20 | **19** |
| sum_errors | 70 | **66** |
| link units | 209 | 210 |
| unresolved | 974 | **991（字面上升）**：resultDefinition「unresolved 不升」字面未满足；link-gate 按 units 209→210 增长期视野扩大判 ADVISORY 非回归，最终口径待 lead 确认 |
| link duplicates | 0 | 0 |

命令：

```bash
python3 pipeline/probe_compile.py s2
python3 pipeline/link_probe.py --check
python3 pipeline/check_annotations.py
```

`check` 尾部：窗口时 `0 new errors + 17 frozen(advisory), 52 warnings — PASS`；本轮复验为 `51 warnings — PASS`（共享树 #568 在途，警告数随他人写入变化，非本卡回归）。

窗口内 `tools/run_apply_export_idalib.py` RC0、`pipeline/cli.py codegen all --skip-probe` RC0、`link_probe --check` RC0（duplicates 0；unresolved 字面 +17 按上述 ADVISORY 口径）。另：窗口内 `pipeline/gen/stages/stage5_fixup.py` mtime `08:44:42`（#568 在途）与本次 codegen 同窗，ok +1 不单独归因本卡。
