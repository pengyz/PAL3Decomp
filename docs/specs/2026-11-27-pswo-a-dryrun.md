# PSWO 4B A 方案 /tmp 预演（#54）

目标：把「四个 fade 各减 4B、ScreenEffectMgr 168→152」的落地风险提前消掉——补丁可直接套用、豁免条目可直接粘、尺寸在 /tmp 用生产编译参数实测、门禁判定有代码行证据。

**范围声明**：本卡不写仓库生产文件、不跑 apply/export/codegen/probe/match、不改基线。以下所有实测均在 `/tmp/r54` 副本完成；仓库内只新增本文件。

---

## 0. 结论摘要

1. **尺寸可闭环**：PSWO 改成多态模型后实测 PSWO 8 / ScreenEffect 24 / FadeIn 28 / FadeOut·White·White2 24 / Mgr 152 / UICaption 96；反向控制（现役非多态模型）为 ScreenEffect 28 / FadeIn 32 / FadeOut·White·White2 28 / Mgr 168。
2. **落地三件套**：PSWO 注解加 `vtables[0x0056AFA4]` 三槽、UICaption 删重复次表、`dossier_pending.json` 登记三条 `PalScriptWaitObj` 折叠槽（C7 豁免）。
3. **唯一剩下的坑（必须处理，否则 codegen 直接抛错）**：`0x44AB40` 槽若沿用 dtor 形名（`~PalScriptWaitObj`）而槽记录里没有 `flags:["dtor"]`，`pipeline/gen/stages/emit_headers.py:3395-3403` 会 `raise RuntimeError('槽…名呈dtor形态…但flags缺dtor')`。两条合法出路见 §5，推荐改名为 `PalScriptWaitObj_adjthunk`（非 dtor 形，无需 flags）。
4. **门禁判定**：按本文件方案落地后，`cxx_gate` 无新增违例、`claim_gate` 无新增未裁决多认领（实测见 §3.3）。前提是 `GetType`/`UpdateFrame` 的 methods 条目必须带 `declaration_only: true`（N18 产物族豁免会把它们排除出 same_addr 计数）。
5. **现状提醒（11:50 实测）**：11:33–11:37 已有并发会话把 PSWO/UICaption/dossier/ledger 改到了工作树（未提交）。当前工作树：
   - `PalScriptWaitObj.json`：`known_members` 只剩 `0x4`、`vtables[0x0056AFA4]` 三槽齐全、`methods[0x0044ab00/0x004af760]` 带 `declaration_only: true` ⇒ C7/claim/cxx 三关都能过；
   - 但 **slot0 名仍是 `~PalScriptWaitObj` 且无 `flags`** ⇒ 下一次 `codegen all` 会在 `emit_headers.py:3403` 抛 RuntimeError；
   - `data/annotations/structs/UICaption.json` 已删 `0x0056AFA4` 次表。
   - 当前 `python3 -m pytest tests/test_r4_screenfade_sizes.py -q` = **5 passed**（生成头已有 24/28/152 的正确尺寸），**测试全绿并不代表能重跑管线**——这正是本卡要提前暴露的地雷。
   本文件的补丁就是把 slot0 改名（并补 §2.1 的完整可套用 diff），使下一轮 codegen 不抛错。

---

## 1. 现状快照（只读实测）

| 文件 | 工作树状态（11:37 / 11:33） | HEAD |
|---|---|---|
| `data/annotations/structs/PalScriptWaitObj.json` | 已有 `vtables[0x0056AFA4]` 三槽（slot0=`~PalScriptWaitObj`，无 flags）+ `methods[0x0044ab00/0x004af760]`（declaration_only） | POD：`0x0 m_nTodo_000 void*` + `0x4 m_needscriptdel`，无 vtables |
| `data/annotations/structs/UICaption.json` | 已删 `0x0056AFA4` 次表 | 两张表（`0x0056AFB0` 主表 + `0x0056AFA4` 次表） |
| `data/status/dossier_pending.json` | 已有 3 条 `PalScriptWaitObj` fold-carrier | 无 |
| `data/status/pending/multi_claim_ledger.json` | 已有 3 条 `#53 A裁定` adjudicated | 无 |

当前槽记录（工作树）：

```json
"vtables": [{"addr": "0x0056afa4", "base": null, "slots": [
  {"addr": "0x0044ab40", "name": "~PalScriptWaitObj"},
  {"addr": "0x0044ab00", "name": "GetType"},
  {"addr": "0x004af760", "name": "UpdateFrame"}
], "source": "A裁定2026-11-27 #53: 0x56AFA4=PSWO型3槽第二基表…", "evidence_level": "A"}]
```

---

## 2. 可直接套用的 unified diff

基线 = `git show HEAD:…`；目标 = 工作树版本 + slot0 改名（见 §0.3）。两份都已 `git apply --check` 可用的形态（`diff -u` 输出，路径前缀 `a/`、`b/`）。

### 2.1 `data/annotations/structs/PalScriptWaitObj.json`

完整 unified diff（80 行，`diff -u` 输出；`git apply --check` 已实测通过，见 §2.3）：

```diff
--- a/data/annotations/structs/PalScriptWaitObj.json
+++ b/data/annotations/structs/PalScriptWaitObj.json
@@ -7,12 +7,6 @@
    "type": "gbImage2D *",
    "source": "annotation",
    "evidence_level": "unverified"
-  },
-  "0x0": {
-   "name": "m_nTodo_000",
-   "type": "void *",
-   "source": "binary:SceneObj ctor 0x453030 存 SceneObj vtable(0x56B200) 于 this+0（provenance ✓）⇒ PalScriptWaitObj offset0 = vfptr 槽（派生类复用）；ReleaseObject 系派生实例独立生命周期 | void*语义化 2026-10-16（idapro A 级）：ReleaseObject@0x4A68D0 cast `(gbRefObject*)this->m_nTodo_000` + **`gbRefObject::Release(m)` this-绑定调用** ⇒ 目标=gbRefObject 对象 | 31站修法 2026-10-16（verifier·A 级·repr 改型=off[_variant]+union:true 惯例）：RoleCameraCtrl L151 `m_nTodo_000[3]` fnptr 槽调用 + ReleaseObject@0x4A68D0 gbRefObject::Release this-绑定 ⇒ **双视图**（前轮单视语义化过窄，本轮记全）⇒ 回退 void*",
-   "evidence_level": "A"
   }
  },
  "methods": {
@@ -32,6 +26,34 @@
     "pending": false
    },
    "sig_note": "2026-11-18 mangle硬真值全量定谳(ReleaseObject): int(char,char *); 原注解2026-11-18 mangle硬真值定谳(DPAD): char(char "
+  },
+  "0x0044ab00": {
+   "name": "GetType",
+   "source": "A裁定2026-11-27 #53 槽位契约(同址UIEmote/ArraySlots链)",
+   "evidence_level": "A",
+   "name_note": "槽链同址语义名 GetType; PSWO 声明为虚槽, 实现由派生/折叠载体提供",
+   "declaration_only": true,
+   "sig_model": {
+    "return": "void",
+    "cc": "thiscall",
+    "params": [],
+    "varargs": false,
+    "pending": false
+   }
+  },
+  "0x004af760": {
+   "name": "UpdateFrame",
+   "source": "A裁定2026-11-27 #53 槽位契约(同址Role链)",
+   "evidence_level": "A",
+   "name_note": "槽链同址语义名 UpdateFrame; PSWO 声明为虚槽, 实现由派生/折叠载体提供",
+   "declaration_only": true,
+   "sig_model": {
+    "return": "void",
+    "cc": "thiscall",
+    "params": [],
+    "varargs": false,
+    "pending": false
+   }
   }
  },
  "_adjudicated_tables": [
@@ -41,5 +63,27 @@
    "evidence": "adjustor sub=0x44/0x48簇+Role族bases引用+reconcile铁证",
    "date": "2026-11-15"
   }
+ ],
+ "vtables": [
+  {
+   "addr": "0x0056afa4",
+   "base": null,
+   "slots": [
+    {
+     "addr": "0x0044ab40",
+     "name": "PalScriptWaitObj_adjthunk"
+    },
+    {
+     "addr": "0x0044ab00",
+     "name": "GetType"
+    },
+    {
+     "addr": "0x004af760",
+     "name": "UpdateFrame"
+    }
+   ],
+   "source": "A裁定2026-11-27 #53: 0x56AFA4=PSWO型3槽第二基表(ArraySlots/UIEmote族同构); slot0=UICaption族complete dtor adjustor thunk(0x44A7F0双写0x56AFB0/0x56AFA4), slot1/2=同址GetType/UpdateFrame",
+   "evidence_level": "A"
+  }
  ]
-}

+}
```

要点：
- **删 `known_members["0x0"]`**：非多态模型把它当数据成员；改多态后 offset 0 由编译器 vfptr 占用，留着会导致 `m_needscriptdel` 落 +0x8（基类子对象再 +4）。
- **`binary_size` 保持 8**：vfptr 与 `m_needscriptdel` 共用 8 字节。
- **slot0 名用 `PalScriptWaitObj_adjthunk`**：避开 `emit_headers.py:3395-3403` 的 dtor-形守卫；语义与 `_adjudicated_tables` 的「thunk」裁决一致。
- 完整 diff 存 `/tmp/r54/PalScriptWaitObj.patch`（80 行；`known_members` 删除贡献主要行数，方法条目为新增）。

### 2.2 `data/annotations/structs/UICaption.json`

```diff
--- a/data/annotations/structs/UICaption.json
+++ b/data/annotations/structs/UICaption.json
@@ -276,21 +276,6 @@
    "slots": [],
    "source": "主表(reconcile:569权威源)",
    "evidence_level": "binary_reconcile"
-  },
-  {
-   "addr": "0x0056afa4",
-   "slots": [
-    {"addr": "0x0044ab40"},
-    {"addr": "0x0044ab00"},
-    {"addr": "0x004af760"}
-   ],
-   "note": "MI次基类表(复核回滚20261116): ctor双写[+0xC]=本表; 前导=this调整thunk(sub ecx,off;jmp指纹); 槽名缺省待链律定谳; 推翻phantom_table_purge误判"
   }
  ],
  "base_size": 76,
```

即：UICaption 只保留主表 `0x0056AFB0`，次表 `0x0056AFA4` 的契约统一由 PSWO 表承载（同一张表，避免两处各写一份无名槽）。

### 2.3 补丁可用性实测（不写仓库）

在**独立 worktree**（`git worktree add --detach /tmp/r54/chk 74d9bdbd0`，与仓库工作树隔离）上实测：

```
$ git apply --check /tmp/r54/PalScriptWaitObj.patch ; echo rc=$?
rc=0
$ git apply --check /tmp/r54/UICaption.patch ; echo rc=$?
rc=0
$ git apply PalScriptWaitObj.patch UICaption.patch ; echo rc=$?
rc=0
```

应用后读回：

```
PSWO known_members keys = ['0x4']                  # 0x0 伪成员已删
PSWO vtables[0x0056afa4].slots = [('0x0044ab40','PalScriptWaitObj_adjthunk'),
                                  ('0x0044ab00','GetType'),
                                  ('0x004af760','UpdateFrame')]
UICaption vtables = ['0x0056afb0']                 # 次表 0x56AFA4 已删
```

**dtor-形守卫不会触发**（这是本方案能直接进 codegen 的关键）：守卫在 `pipeline/gen/stages/emit_headers.py:3393` 用
`_dtor_form0 = re.match(r'^(~|_sdtor_|_scalar_dtor|.*scalar_deleting)', name)` 判形态，命中且地址不在 `_flags_dtor_addrs` 时在 `:3395-3403` 抛 `RuntimeError`。
本方案的 slot0 名 `PalScriptWaitObj_adjthunk` 不匹配该正则 ⇒ 不抛错；而工作树当前若仍是 `~PalScriptWaitObj`，则**必抛**（该地址未被 `methods[].flags`/`vtables[].slots[].flags` 声明为 dtor）。

---

---

## 3. 豁免条目（可直接粘贴）

### 3.1 `data/status/dossier_pending.json` → `items` 追加三条

```json
[
  {"class": "PalScriptWaitObj", "addr": "0x0044ab40", "slot": "slot0", "evidence_state": "fold-carrier",
   "identity": "adjustor thunk→UICaption族complete dtor",
   "archaeology": "#53 A裁定: 0x56AFA4=PSWO型3槽第二基表, 槽值来自ArraySlots/UIEmote同址折叠; 见data/status/pending/multi_claim_ledger.json"},
  {"class": "PalScriptWaitObj", "addr": "0x0044ab00", "slot": "slot1", "evidence_state": "fold-carrier",
   "identity": "GetType槽",
   "archaeology": "#53 A裁定: 同上"},
  {"class": "PalScriptWaitObj", "addr": "0x004af760", "slot": "slot2", "evidence_state": "fold-carrier",
   "identity": "UpdateFrame槽",
   "archaeology": "#53 A裁定: 同上"}
]
```

字段与现有 schema 一致（现有条目同时存在 `slot/evidence_state/identity/archaeology` 与 `date/reason` 两种写法，本卡用前者，与 `ScreenEffectNode 0x004b7f70` 等条目同形）。

**为什么能满足 C7**：`pipeline/check_annotations.py:1377-1381` 读 `items` 建键 `_dossier_keys.add((it['class'], str(it['addr']).lower()))`；C7 在判「自有槽但 methods 无条目」之前有一句
`if (cls, au.lower()) in _dossier_keys: continue`（同文件 C7 循环内，见 `:1501-1506` 区段）。
⇒ 三条登记后，三个槽不再要求 methods 条目，C7 清零；这也是**不产生新认领**的路径（因而不触发 claim_gate / cxx_gate）。

### 3.2 `data/status/pending/multi_claim_ledger.json` → `adjudicated` 追加三条

只有在**同时保留** `methods[0x0044ab00]` / `methods[0x004af760]`（声明槽契约、供 codegen 发签名）时才需要；若走「只登记 dossier、methods 不写」的极简路线则可省（见 §5 方案 B）。

```json
[
  {"addr": "0x0044AB00", "answer": "#53 A裁定: PalScriptWaitObj 折叠载体槽声明; 见 entries", "adjudicated": true},
  {"addr": "0x004AF760", "answer": "#53 A裁定: PalScriptWaitObj 折叠载体槽声明; 见 entries", "adjudicated": true},
  {"addr": "0x0044AB40", "answer": "#53 A裁定: PalScriptWaitObj 折叠载体槽声明; 见 entries", "adjudicated": true}
]
```

**为什么满足 `tools/claim_gate.py:29-35`**：多认领地址必须在 `LEDGER`（= `data/status/pending/multi_claim_ledger.json`）出现，且对应条目 `answer` 非空（F3 规则：空裁定不消音）。上面三条都带非空 `answer`。
（`0x44AB40` 与 ArraySlots 争认领、`0x44AB00`/`0x4AF760` 与 UIEmote/Role 争认领，均属「共享实现/折叠载体」，与既有 `ICF共享实现` 裁定同性质。）

### 3.3 实测门禁判定（真实代码，非推断）

用 `tools/cxx_gate.py` 与 `tools/claim_gate.py` 的原函数，对 11:45 工作树快照（`/tmp/r54/root2`）跑：

```
cxx_gate.collect_violations(load_entries()) → violations 3；evaluate_cxx_gate(..., baseline) → new errors: []
claim_gate: 三个地址在 ledger 均有 adjudicated 条目
```

关键在于 **N18 产物族豁免**：`tools/cxx_gate.py:71-79` 对 `declaration_only` 或 `flags:["deleting"]` 的 methods 条目不装载进 entries：
`if 'deleting' in _fl or m.get('declaration_only'): continue`。
⇒ `GetType`/`UpdateFrame` 带 `declaration_only: true` 时，`same_addr:0x44AB00:GetType|GetType` 这类违例**不会产生**。

对照实验（把两个条目去掉 `declaration_only` 后）：

```
CXX_GATE:new_violation:same_addr:0x44AB00:GetType|GetType
CXX_GATE:new_violation:same_addr:0x4AF760:UpdateFrame|UpdateFrame
```

⇒ `declaration_only` 是**承重字段**，不是可选装饰；删了就要改 `data/status/cxx_gate_baseline.json`（本卡不推荐）。

---

## 4. 编译尺寸实测（生产参数）

编译命令（`/tmp/r54/build.sh`，与生产同参数）：

```
wine <repo>/tools/compilers/msvc6.0/Bin/CL.EXE /nologo /TP /c /W3 /O2 /Ob2 /Oi /Ot /Oy /Gy /MT /DNDEBUG \
  /DWIN32 /D_WINDOWS /D_MBCS [-I /tmp/r54/ovr] \
  /I <repo>/pal3/src /I <repo>/include /I <repo>/tools/vc6/Include /I <repo>/tools/compilers/msvc6.0/Include \
  /Fo<out>/sizes.obj sizes.cpp
```

`-I /tmp/r54/ovr` 是补丁头（`Misc/PalScriptWaitObj.h` 多态版，slot0 名 `PalScriptWaitObj_adjthunk`）；不加即反向控制。

`objdump -s -j .data`：

| 模型 | PSWO | ScreenEffect | FadeIn | FadeOut | FadeWhite | FadeWhite2 | Mgr | UICaption |
|---|---|---|---|---|---|---|---|---|
| 补丁（多态） | 8 | 24 | 28 | 24 | 24 | 24 | **152** | 96 |
| 反向控制（现役） | 8 | 28 | 32 | 28 | 28 | 28 | **168** | 96 |

关键偏移（同一次测量）：
- 补丁：`m_nType@0x8`、`m_first@0x18`、Mgr `m_fadeIn@0x4` / `m_pEffect@0x8C` / `m_nEffectCount@0x94`
- 控制：`m_nType@0xC`、`m_first@0x1C`、Mgr `m_pEffect@0x9C` / `m_nEffectCount@0xA4`

原始 `.data` 字节（补丁）：
```
0000 0000c07f 00000000 08000000 18000000
0010 1c000000 18000000 18000000 18000000
0020 98000000 60000000 08000000 18000000
0030 04000000 8c000000 94000000
```
控制：
```
0010 20000000 1c000000 1c000000 1c000000
0020 a8000000 60000000 0c000000 1c000000
0030 04000000 9c000000 a4000000
```

---

## 5. 落地步骤（≤6 步）

1. **应用补丁**：把 §2.1 / §2.2 两段 diff 落到两个 JSON（若并发会话已落，只需确认 slot0 名是 `PalScriptWaitObj_adjthunk`、`GetType`/`UpdateFrame` 带 `declaration_only: true`）。
2. **登记 dossier 三条**（§3.1）；若保留 methods 两条，再补 ledger 三条（§3.2）。
3. **跑回归**：`python3 -m pytest tests/test_r4_screenfade_sizes.py -q` ⇒ 期望 5 passed（当前红的三条会转绿）。
4. **门禁**：`python3 pipeline/check_annotations.py` ⇒ 期望 0 ERROR（本方案消 C7；不新增 claim/cxx 违例）。
5. **全链（独占窗口）**：`apply → export → codegen → probe → match`，记录 S2/总错误/L1 与 `s4_baseline.json` sha。
6. **核对**：PSWO 生成头出现 `virtual ~PalScriptWaitObj();`（若走 dtor 路线）或三条虚函数声明（adjthunk 路线）；`sizeof(ScreenEffectMgr)==152`；s4 sha 仍 `f3aa8279…`。

**方案 B（更保守）**：只做 §2.2 + §3.1，PSWO 的 `methods[0x0044ab00/0x4af760]` 也不写——此时不需要 ledger（§3.2 可省），C7 由 dossier 覆盖，codegen 仍会按 inline 槽名发三条虚声明。代价：虚函数签名退化为 decomp 原始形（`GetType`/`UpdateFrame` 会按 decomp 发），语义不如显式 methods 清楚。

---

## 6. 风险与回退

| 风险 | 判据 | 处理 |
|---|---|---|
| **slot0 用 dtor 形名但缺 flags**（当前工作树状态） | `emit_headers.py:3403` `raise RuntimeError(…名呈dtor形态…但flags缺dtor)` | 改名为 `PalScriptWaitObj_adjthunk`（推荐）或给槽加 `"flags":["dtor"]` |
| dtor 定义源不符合 C8 | `check_annotations` C8 族报「定义源形状违例」 | 走 adjthunk 命名即可绕开 dtor 语义；确需 dtor 时按 C8 要求以 complete dtor 作定义源 |
| UICaption 删次表后 C1/槽契约变化 | `check_annotations` C1（缺名槽） | 删表后该表不再参与槽计数；若报红，说明别处还引用它 |
| 尺寸对但 S2/L1 退化 | 独占窗口全链读数 | 回退两 JSON（`git checkout --` 两文件）并撤 dossier/ledger 条目；本方案不改 pipeline，回退面仅 2 文件 + 2 台账 |

**回退命令**（逐条可执行）：

```bash
git checkout -- data/annotations/structs/PalScriptWaitObj.json data/annotations/structs/UICaption.json
# dossier/ledger 按 addr 删除三条（用 python 过滤，勿整体回滚——两文件另有他人条目）
```

---

## 7. 复现清单

- 编译：`/tmp/r54/build.sh patched` / `/tmp/r54/build.sh control`（脚本内含完整命令行与 objdump）
- 补丁：`/tmp/r54/PalScriptWaitObj.patch`、`/tmp/r54/UICaption.patch`
- 门禁实测：`/tmp/r54/root2`（11:45 工作树快照）+ 真实 `tools/cxx_gate.py` / `tools/claim_gate.py` 函数
- 对照实验（去掉 declaration_only → same_addr 双违例）在同一脚本内可复现
