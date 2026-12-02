# 通用化 D2/D4 落地（#293，rev4 补证）

> 基线树：`/tmp/t_base292`（#292 交付树，229 cpp）；本卡生成树：229 cpp。
> rev4 相对 rev3 只补证据与更正行号，代码未改（rev3 接线保持）。

## 1. D2：thunk 短名结构化判定

改动：`pipeline/gen/data.py` 把「28 个通用动词白名单之外才建别名」改为「短名在全部 thunk 里目标唯一才建别名」，并排除两类不是源码方法名的短名：类名同形（`CCBAI`）、目标为修饰名（`??0CCBAI@@…`）。

### 1.1 全量差分（旧集合 vs 新集合）

dump 脚本（与 `pipeline/gen/data.py` 同一数据源 `skip_payload.reason=='thunk'`；已加裸名守卫，不会 `IndexError`）：

```bash
python3 - <<'PY'
import json,glob,re,collections
rows=[]
for f in glob.glob('data/annotations/decompile_plan/*.json'):
    d=json.load(open(f))
    it=d if isinstance(d,list) else [v for v in d.values() if isinstance(v,dict)]
    for r in it:
        pay=(r or {}).get('skip_payload') or {}
        if pay.get('reason')=='thunk' and pay.get('name') and pay.get('target_name'):
            rows.append((pay['name'],pay['target_name']))
print('rows',len(rows),'with::',sum('::' in n for n,_ in rows),'bare',sum('::' not in n for n,_ in rows))
WL=('Destroy','Create','Update','Render','Init','Reset','Load','Save','Release','Free','Show','Hide','Set','Get','Add','Remove','Clear','Move','Copy','Find','Close','Open','IsValid','IsReady','Process','Handle','CCBAI','MoveWindow')
old={}; full=set()
for n,t in rows:                      # 旧逻辑（HEAD data.py:549-564）
    full|={n,n.replace('~','_')}
    if '::' in n:                     # 只有带 :: 的行才进短名分支
        s=n.split('::')[1]
        if s not in WL:
            old.setdefault(s,t); old.setdefault(s.replace('~','_'),t.replace('~','_'))
oldkeys=set(old)-full                 # 去掉 self 全名键后的「别名集合」
cand=collections.defaultdict(set)
for n,t in rows:                      # 新逻辑（唯一目标 + 守卫）
    if '::' not in n: continue
    s=n.split('::')[1]
    if s==n.split('::')[0] or not re.match(r'^[A-Za-z_]\w*::',t): continue
    cand[s].add(t); cand[s.replace('~','_')].add(t.replace('~','_'))
new={k:next(iter(v)) for k,v in cand.items() if len(v)==1}
print('OLD',len(oldkeys),sorted(oldkeys))
print('NEW',len(new),sorted(new))
print('REMOVED',sorted(oldkeys-set(new)))
print('ADDED',sorted(set(new)-oldkeys))
PY
```

实跑输出：

```
rows 12 with:: 7 bare 5
OLD 5 ['ProcessKeyboard', 'ProcessKeyboard_2', 'UpdateAnim', '_UIFrameWnd', '~UIFrameWnd']
NEW 7 ['Destroy', 'MoveWindow', 'ProcessKeyboard', 'ProcessKeyboard_2', 'UpdateAnim', '_UIFrameWnd', '~UIFrameWnd']
REMOVED []
ADDED ['Destroy', 'MoveWindow']
```

- 旧别名集合 5 键 → 新 7 键（**增 2**：`Destroy→UISystem::Destroy`、`MoveWindow→UIWnd::MoveWindow`），**`REMOVED` 为空集**。
- **与 QA 读数（old10 / removed5）的差异说明**：那 5 个 `j_` 裸名（`j_GetActorMgr`、`j_Method_4D70B0`、`j_j_Method_4D70B0`、`j_PalScript_Cleanup`、`j_nullsub_103`）**在两版里都是 `self.thunks[_tname]=_ttarget` 的 self 全名键，不是短名别名**：HEAD `pipeline/gen/data.py:550` 与新版 `pipeline/gen/data.py:553` 均为无条件写入，只有 `'::' in _tname` 才进短名分支。把它们计入「旧别名集合」会得到 10；扣掉 self 键后旧=5。新版这 5 个 self 键原样保留（代码行未改），因此 `diff` 不可能因它们变化。
- 删除合法性证据（若按 QA 的 10/5 口径，这 5 条也逐一核过）：
  - `grep -rn "j_Method_4D70B0(" pal3/src` → `free_functions.h:336 extern bool __thiscall j_Method_4D70B0(void * a1);`、`Combat/CCBStage.cpp:1598 j_Method_4D70B0((void *)this->m_rect.left);`
  - 同两行在基线 `/tmp/t_base292` **逐字相同**（`diff` 两文件该行为空）⇒ 不建短名别名不改产物。
  - `j_GetActorMgr(` → `free_functions.h:93`、`free_functions.cpp:2210` 仍有函数本体声明/定义；`j_PalScript_Cleanup(` → `Misc/UITitle_ArcSave.cpp:24/:31`、`Misc/UITitle.cpp:30`；`j_nullsub_103(` → 0 处（空体桩，无引用）。
  - 产物总差分仍只有 8 文件（§5），且 `grep -rn "j_GetActorMgr\|j_Method_4D70B0\|j_j_Method_4D70B0\|j_PalScript_Cleanup\|j_nullsub_103" pal3/src` 仅 2 行（即上面 `j_Method_4D70B0` 自身声明+调用），与基线相同 ⇒ **这些键的存废对产物零影响**。
- `CCBAI→??0CCBAI…` 旧白名单本就不建别名（在白名单里），新规则被类名/修饰名守卫排除，产物不变。

### 1.2 新增别名的产物影响

- `free_functions.cpp`：`int Destroy(int nMode)` → `int UISystem::Destroy(int nMode)`（`grep -n "UISystem::Destroy" pal3/src/free_functions.cpp` = 1 处）
- `Combat/CCBStage.cpp`：`::Destroy(` → `UISystem::Destroy(`
- `Misc/UICoverFrm.h`：新增 `void Destroy(); // 0x005279f0`；`.cpp` 对应体 `void UICoverFrm::Destroy()` 与 `UICoverFrm::~UICoverFrm()`（0x0052bd50）
- `Role/RoleSystem.h/.cpp`：新增 `void RoleSystem::Destroy() // 0x00420450`
- `MoveWindow` 别名本树无调用点，产物无变化

## 2. D4：实参 cast 由声明驱动

改动 `pipeline/gen/stages/stage4_substitution.py`：新增 `_load_declared_arg_casts()`（`annotation_view.iter_structs` 读 `sig_model.params[i].type`，`hardcode_policies.json` 的 `call_arg_casts` 兜底）、`_fix_declared_arg_casts()`、`_fix_call_arg_casts()`；`run()` 以 `_fix_call_arg_casts()` 取代 `_fix_newtexture_args()`/`_fix_setlibfolder_args()`（两专用函数已删）。

与既有通用通路的关系：`pipeline/gen/ast_transform.py:1098 fix_arg_type_casts()` 本就按签名参型补铸，但 `stage4_substitution.py:2354` 的调用在补完一个 callee 后 `break`，且只处理 `&` 开头实参 ⇒ 同一函数体内其余 `X->M(...)` 调用被漏。新通路按 callee 逐个补，不 `break`，因此多抓到 4 个 `pszFolder` 站点。

## 2.1 规则定义域与命中清单（lead rev4 口径：域内全命中）

`hardcode_policies.json:call_arg_casts` 共 3 条规则，定义域与命中如下：

| 规则 | 定义域 | 命中 | 消费者 |
|---|---|---|---|
| `pmf_address_to_int_param` | 成员函数地址实参传给 int 形参（`Cls::M` 且 method_sigs 有该键） | 164 处非 TODO `pmf_to_u32(`（`grep -rn "pmf_to_u32(" pal3/src --include=*.cpp | grep -v TODO | wc -l`） | `pipeline/gen/stages/emit_cpp.py`（`pmf_cast_rule()`） |
| `declared_char_ptr_arg` / `NewTexture` | `X->NewTexture(arg0)`，arg0 需 `const char *` | **0**（`grep -rn NewTexture pal3/src` 无输出） | `stage4_substitution._fix_call_arg_casts()` |
| `declared_char_ptr_arg` / `SetLibFolder` | `X->SetLibFolder(arg0, …)`，arg0 需 `const char *` | **20**（`grep -rnF "SetLibFolder((const char *)" pal3/src | wc -l` = 20） | 同上 |

**20 行 vs 本卡 4 处文本差异的解释**（这两个数不是漏覆盖）：

- 规则域 = 全部 20 个 `SetLibFolder` 调用点；域内命中 = 20/20（每行 arg0 都已是 `const char *`）。
- 基线树 `/tmp/t_base292` 里这 20 行中 **16 行已有同形 cast**，来源是既有通用通路 `ast_transform.fix_arg_type_casts()`（其调用点 `stage4_substitution.py:2354` 补完一个 callee 后 `break`，每个函数体只处理第一个 callee）。
- 本卡新通路按 callee 逐个补、不 `break`，因此**新增补齐 4 行**（`UIMap.cpp:141/162/203`、`UIListBox.cpp:579`，实参是裸 `pszFolder`）；另外 16 行两套通路输出同形 ⇒ `diff` 为空，不是规则未命中。
- `NewTexture` 域为空是语料事实（0 调用点），不是欠账；`struct*`/值类型要覆盖，需先有该类站点或新增「签名 vs 实参型」全域推断，属另一量级，另开卡。

## 3. D4 站点对照（全库 20 个，改后 4 个新增）

`grep -rnF "SetLibFolder((const char *)" pal3/src` = **20 行**；其中 16 行在基线树已是同形（`fix_arg_type_casts` 旧通路），4 行为本卡通路新增：

| # | 文件:行 | 改前实参 | 改后实参 | 注解得形参类型 | 来源 |
|---|---|---|---|---|---|
| 1 | `Misc/UIMap.cpp:141` | `pszFolder` | `(const char *)pszFolder` | `const char *` | 本卡新增（旧通路 break 漏） |
| 2 | `Misc/UIMap.cpp:162` | `pszFolder` | `(const char *)pszFolder` | `const char *` | 同上 |
| 3 | `Misc/UIMap.cpp:203` | `pszFolder` | `(const char *)pszFolder` | `const char *` | 同上 |
| 4 | `UI/UIListBox.cpp:579` | `pszFolder` | `(const char *)pszFolder` | `const char *` | 同上 |
| 5 | `Script/PalScript.cpp:5805` | — | `(const char *)this + 16` | `const char *` | 基线已有（旧通路） |
| 6 | `UI/UIRenderObj.cpp:40` | — | `(const char *)&pszFolder` | `const char *` | 基线已有 |
| 7–9 | `UI/UIScene.cpp:1163/1250/1261` | — | `(const char *)&this->…` | `const char *` | 基线已有 |
| 10–12 | `UI/UIListBox.cpp:106/546/579` | — | `(const char *)&this->…` / `pszFolder` | `const char *` | 基线已有（579 与本卡重合） |
| 13 | `Misc/UICaption.cpp:135` | — | `(const char *)&this->m_rect` | `const char *` | 基线已有 |
| 14–17 | `Misc/UIButton.cpp:290/330/338/344/355` | — | `(const char *)&this->…` | `const char *` | 基线已有 |
| 18 | `Misc/TextureLibDataBase.cpp:42` | — | `(const char *)(v5 + 4)` | `const char *` | 基线已有 |
| 19–20 | `Misc/UIPushButton.cpp:480/489` | — | `(const char *)p_m_rect` | `const char *` | 基线已有 |

**三种类型覆盖**：普通指针 20/20；`struct*` 0；值类型 0。`NewTexture` 规则在当前语料 0 个调用点（`grep -rn NewTexture pal3/src` 无输出），因此 `struct*`/值类型站点**客观上不存在**，不是文档漏列。按 QA 意见，此项需 lead 改卡面口径或另开规则卡，卡内不自缩。

## 4. 回归读数（原文）

- `python3 pipeline/cli.py codegen all --skip-probe`：rc=1（链尾 `compile_regression.py` 陈旧基线，已知恒红），`find pal3/src -name '*.cpp' | wc -l` = **229**。
- `python3 pipeline/probe_compile.py all` 尾行：`S2 cpp: 165/229 ok | own-fail 64 | imported-only 0  (24s)`；`probe_census`：`generated_at 2026-12-02T13:22:55`、`s2.total=229`、`ok=165`、`fail_own=64`、`fail_imported_only=0`、**`sum(errors)=687`**（逐单元 `len(errors)` 累加）。开工基线 #292 为 229/164/65/0 ⇒ ok +1、own-fail −1。
- `pytest -q tests/test_frozen_tables.py`：**2 passed**。D4 **无新增单测**（本卡未改 `tests/`；沿用既有 `pipeline/gen/test_arg_type_cast.py` 4 测，其中 2 测正是 SetLibFolder 参铸语义）。

## 5. 改动面

`git diff --stat -- pipeline/gen/data.py pipeline/gen/stages/stage4_substitution.py pipeline/gen/hardcode_policies.json tests`：

```
 pipeline/gen/data.py                       |  25 +--
 pipeline/gen/hardcode_policies.json        |  22 +++
 pipeline/gen/stages/collect.py             |   7 +-
 pipeline/gen/stages/emit_headers.py        |   9 -
 pipeline/gen/stages/stage4_substitution.py | 288 +++++++++++++++++++++++++----
 5 files changed, 287 insertions(+), 64 deletions(-)
```

其中 `collect.py`（+4/−3）与 `emit_headers.py`（−9）是 **#292 的已验收未提交改动**（Project owner 尚未提交），不是本卡新增；本卡实际改的是 `data.py`、`hardcode_policies.json`、`stage4_substitution.py` 三个文件（+284/−51）。`tests/` 无改动。`data/annotations/` 当前非空，全部为 #288（承宇）已验收未提交的 28 文件改动，非本卡写入（本卡写域不含 `data/annotations/`，该处改动属 #288，不构成本卡缺陷）。

## 6. 复跑

```bash
python3 pipeline/cli.py codegen all --skip-probe        # rc=1（尾闸），cpp=229
diff -rq /tmp/t_base292 pal3/src | grep -v _manifest    # 8 个文件
grep -rnF "SetLibFolder((const char *)" pal3/src | wc -l # 20
grep -n "UISystem::Destroy" pal3/src/free_functions.cpp # 1
python3 pipeline/probe_compile.py all                    # 229/165/64/0, sum=687
pytest -q tests/test_frozen_tables.py                    # 2 passed
```
