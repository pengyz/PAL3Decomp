# 管线「按符号名/地址特化」残留普查与处置建议（#498，只读）

## 0. 结论

全量扫描 `pipeline/**`（排除 `_archive/`、`test_*`、`probes_*`）后，**符号名/地址特化**收敛为 **8 个候选**（共 222 个条目），另有两类「地址范围常量」与「前缀形态判据」不属符号特化，单列保留。

处置分档：**可删 29 条（4 组，均给两态）/ 迁注解或声明面 143 条（3 组）/ 保留 21 条（2 组）/ 待定 29 条（2 组）**。另有 1 组（`_KNOWN_DECL` 8 条）已实测为死白名单，直接列入可删。

## 1. 扫描方法与边界

```bash
# 1) 6 位以上十六进制（地址）字面量
grep -nE '0x0?[0-9A-Fa-f]{6,}' -r pipeline --include='*.py' | grep -v _archive
# 2) 带引号的类名/method 名
grep -nE "['\"][A-Za-z_~][\w:<>~*& ]{2,40}::[\w~]+['\"]" -r pipeline/gen
# 3) 顶层常量表（frozenset/{} 名单）
grep -nE '^[A-Z_]{3,}\s*=\s*(frozenset\(|\{|\[])' pipeline/gen/**/*.py
```

排除：`_archive/`（历史脚本）、`test_*`（测试夹具里的样本地址/名不算管线特化）、`ida/probe_*`（一次性探针）。

## 2. 候选总表

| # | 位置 | 条目数 | 判据类型 | 机制分类 | 处置 |
|---|---|---|---|---|---|
| S1 | `pipeline/gen/tables.py:13-56` `_GB_REF_PARAM_FUNCS` | 34 | 名字匹配（尾名 / `Cls::Name`） | codegen 语法（Hex-Rays 丢 `&`） | 14 死→**可删**；20 活→**迁头文件反射** |
| S2 | `pipeline/gen/stages/stage5_fixup.py:2283-2310` `_C2664_RULES` | 19 | 名字匹配（尾名 / `Cls::Name`） | codegen 语法（decomp 实参类型丢失） | **迁 sig_model/声明面**（无死条） |
| S3 | `pipeline/gen/reattrib.py:45-62` `ROUTED_BATCH0_NAMES`+`EXCLUDED_…` | 30 | 名字匹配（裸名） | 数据缺口（归属未定）+门禁 | 5 死→**可删**；25 **待定** |
| S4 | `pipeline/gen/stages/collect.py:21-72` `CLASS_DIRS` | 104 | 名字匹配（类名） | 数据缺口（注解无 dir 字段） | **迁 schema（加 dir）** |
| S5 | `pipeline/check_annotations.py:1436-1443` `_KNOWN_DECL` | 8 | **名字+地址** | 数据缺口（迁移遗留白名单） | **可删**（真两态已过） |
| S6 | `pipeline/gen/stages/emit_headers.py:65-67` `_MACRO_CONFLICT_NAMES` | 10 | 名字匹配 | 平台语法（Win32 宏同名） | **保留**（当前 1 个在用） |
| S7 | `pipeline/gen/stages/stage4_substitution.py:2087-2100` `_CRT_ARG_TYPES` | 13 | 名字匹配 | SDK/CRT 签名 | 2 死→**可删**；11 **保留/迁 include 原型** |
| S8 | `pipeline/gen/stages/stage5_fixup.py:813-816` `_PTR_RETURN_FUNCS` | 4 | 名字匹配 | codegen 语法（decomp 签名缺返回指针） | **待定**（4 个均活） |

## 3. 逐条证据

### S1 `_GB_REF_PARAM_FUNCS`（tables.py:13-56）

原文（节选）：

```python
_GB_REF_PARAM_FUNCS = {
    'Translate': {0},
    ...
    'gbMatrixStack::Rotate': {2: {1}, 1: {0}},   # 元数感知
    'gbRay::IsColTriangle': {4: {0, 1, 2, 3}, 3: {0, 1, 2}},
```

- 判据类型：名字匹配——裸尾名（`Translate`）会跨类命中，`Cls::Name` 才限定。历史注释已记录裸键 `GetPosition` 因跨类误伤被删。
- 机制：**codegen 语法**（Hex-Rays 把 `gbVec3D &` 渲染成 `gbVec3D *`，需按被调方声明补 `&`）。SDK 头本身有正确引用形可反射：`include/gbengine/gbengine_types.h:195 float IntersectPlane(struct gbVec3D & p0, ...)`、`:201 int IsColTriangle(struct gbVec3D & p0, ...)`、`gbAudio.h:220 SetListenerOrientation(gbVec3D&, gbVec3D&)`。
- 死键实测（生成树 0 调用）：`LeftTranslate/MakeMatrix/IsColPoint/IsColQuad/IsColSphere/GetSphere/GetCollideOBB/SetVelocity/SetOrientation/GetListenerPosition/PushMessage/GetViewport/GetViewSizeOnNearPlane/GetViewPort` **14 个**。
- 处置：14 死键**可删**（§4 两态 A）；20 活键**迁头文件反射**（按 SDK decl 的 `&` 生成，而不是按名字查表），迁移前保留。

### S2 `_C2664_RULES`（stage5_fixup.py:2283-2310）

原文：

```python
_C2664_RULES = {
    'PtrArray::SetAt': (0, 'int'),
    ...
    'SendMessageA': (0, 'hwnd'),
    'BinkOpen': (0, 'voidptr'),
```

- 判据类型：名字匹配（`Cls::Name` 或裸尾名 `SendMessageA`/`BinkOpen`）。
- 机制：**codegen 语法**——被调方形参类型存在于 SDK/注解声明，但函数体实参是 Hex-Rays 指针形，需要按形参 cast。可迁移到「被调方 `sig_model`/头声明 → 形参类型 → 实参 cast」，不必按名字列 19 条。
- 活性：19 个键在当前树均有调用（`UIPushButton::CreateFromTemplate` 451 处、`SendMessageA` 352、`RoleSystem::GetPosition` 31…）⇒ 0 死条。
- 处置：**迁注解/声明面**（P2）；在迁移完成前保留，并建议把裸名键（`SendMessageA/Bink*/ComparePointers/AddSoundEntry/LoadAudioFromFile/SetMoveTarget/Vec3Cross/NormalizeDirection/CmdUpdateRolePath`）改成 `Cls::Name` 限定，减少跨类误伤面。

### S3 `ROUTED_BATCH0_NAMES`（reattrib.py:45-62）

- 判据：名字匹配（裸方法名，28 条）+ `EXCLUDED_PENDING_ADJUDICATION` 2 条。
- 机制：**数据缺口**——归属未定，G6 门用它决定「裸调用是否转成员」；每条应在 entity_decisions 有对应归属条目后逐步退出名单。
- 死名（decomp 语料与生成树均 0 出现）：`Create__ovl_1_0`、`FlushCommandQueue`、`ProcCommonTask__ovl`、`PtrVec_InsertN_64`、`operator_` **5 个**。
- 处置：5 死名**可删**（§4 两态 A）；其余 25 条**待定**（逐条归属完成后退出）。

### S4 `CLASS_DIRS`（collect.py:21-72）

- 判据：名字匹配（类名→目录，104 键，`CLASS_DIRS.get(cls, 'Misc')`）。
- 机制：**数据缺口**——`data/annotations/structs/*.json` 无 `dir`/source-path 字段，目录只能靠表；实测 104 键全部对应现存注解类，但 782 个类落 `Misc`。
- 处置：**迁 schema**（struct JSON 增 `dir`，生成时读注解；或按作者路径推导），迁移前保留。

### S5 `_KNOWN_DECL`（check_annotations.py:1436-1443）

原文：

```python
_KNOWN_DECL = {('AStarPathFinder', '0x00401030'),
               ('PalScriptAnimTimer', '0x00438e90'),
               ... ('GRPinput', '0x00402bd0')}
```

- 判据类型：**名字+地址**（这是全库唯一一组"地址键"特化）。
- 机制：**数据缺口**（`declaration_only` 迁移的过渡白名单）；迁移已由 `product_of`/`dtor` 完成——逐条读注解：8 条 `declaration_only` 均为 `None`，全库 `grep '"declaration_only"' data/annotations/structs/` **0 命中**。
- 处置：**可删**。真两态：把 `_KNOWN_DECL=set()` 后跑 `python3 -m pipeline.check_annotations`，输出与原件**逐字相同**（`0 new errors + 17 frozen(advisory), 44 warnings — PASS`）；文件 sha 还原后一致（`3185f3e5…`）。

### S6 `_MACRO_CONFLICT_NAMES`（emit_headers.py:65-67）

- 判据：名字匹配（Win32 宏名 10 个）。
- 机制：**平台语法**（宏与成员同名，需 `#undef` 卫兵）；当前注解里只有 `CreateDialog` 一个方法名命中，其余 9 个是未来安全网。
- 处置：**保留**（平台知识，不是数据缺口，删了会在新类命中时 C2059）。

### S7 `_CRT_ARG_TYPES`（stage4_substitution.py:2087-2100）

原文：

```python
_CRT_ARG_TYPES = {
    'MessageBoxA': {2: 'const char *'},
    ...
    'strcpy': {1: 'char *', 2: 'const char *'},
```

- 判据：名字匹配（CRT 函数名 13 个）。
- 机制：**SDK/CRT 签名**（CRT 原型在 `include/pal3/ida_defs.h`/系统头，可反射）。
- 死键：`MessageBoxW`（0 调用）、`_mbschr`（0 调用）**2 个**；余 11 个活着。
- 处置：2 死键**可删**（§4 两态 A）；11 个**保留**（或后续按 include 原型反射）。

### S8 `_PTR_RETURN_FUNCS`（stage5_fixup.py:813-816）

- 判据：名字匹配（`operator new/GetDlgItem/malloc/calloc` 4 个）。
- 机制：**codegen 语法**（decomp 签名缺"返回指针"，需在指针槽补 cast）。4 个在语料都有命中（221/53/11/3）。
- 处置：**待定**（可迁「已知 SDK 原型」，但优先级低；无死条）。

## 4. 可删项的真两态

### 两态 A：死条目整体删除（S1 14 + S3 5 + S7 2）

做法（临时改，已还原）：

```bash
cp pipeline/gen/tables.py /tmp/bk_tables.py; ...  # 4 文件备份
# 删 S1 14 个 0 调用键、S3 5 个 0 出现名、S7 2 个 0 调用键
python3 pipeline/cli.py codegen all   # RC=1（regression_detector 旧 baseline 漂移，与本案无关）
```

结果：

| 状态 | tree_sha（pal3/src 全量） | check |
|---|---|---|
| 改前 | `dc8a946fb1b58cef7da91c92f415960f340b0d524549f524e876da61acfe985d` | PASS |
| 删 21 条后 | **同值** `dc8a946f…` | PASS（`0 new+17 frozen,44w`） |

⇒ 这 21 条对当前生成树**逐字节无影响**，可删。4 个文件已从备份还原，sha 与改动前一致；`git status pipeline` 只剩 #494 的 2 个 M。

### 两态 B：`_KNOWN_DECL` 置空（S5）

`_KNOWN_DECL = set()` 后 `python3 -m pipeline.check_annotations` 输出与原件逐字相同（`0 new + 17 frozen(advisory), 44 warnings — PASS`）；文件还原后 sha `3185f3e5…` 不变。

## 5. 不属「符号特化」的两类（保留，列出防误判）

- **地址范围/布局常量**：`pipeline/gen/data.py:980-1027`（rdata 0x56A000-0x571000）、`stage4_substitution.py:112/125`（0x56A000/0x401000 边界）、`emit_cpp.py:349-355`（VA 区间与 0x01010101 魔值）、`emit_headers.py:5155-5159`（RDATA_VA/RDATA_END）、`ida/export_full.py:131-135/1434`。判据=地址**范围**/魔值，不是按某符号地址特判。
- **形态/前缀判据**：`data.py:186/806/893`（`_inline_`/`_`/`$` 前缀）、`collect.py:286`（`sub_`）、`emit_headers.py:4944-4956`（`dword_/byte_/unk_` 前缀→类型）、`tables.py:61`（`_SYNTH_PAT` 合成名正则）。判据=名字**形态**，不是具体符号名。

## 6. 统计总表

| 处置 | 组数 | 条目数 |
|---|---|---|
| 可删（已给两态） | 4（S1部分/S3部分/S5/S7部分） | 14+5+8+2 = **29** |
| 迁注解/声明/schema | 3（S1活键/S2/S4） | 20+19+104 = **143** |
| 保留（平台/CRT/安全网） | 2（S6/S7活键） | 10+11 = **21** |
| 待定 | 2（S3活名/S8） | 25+4 = **29** |
| 合计 | 8 组 | **222** |

## 7. 边界

- 只新增本 doc；未改任何仓库代码（两态实验的临时改动已还原，`git status pipeline` 与开工一致：仅 #494 的 `emit_cpp.py`/`stage5_fixup.py` 两个 M）。
- 可删项未在本卡执行（按卡面「列出但不在本卡执行」）。
- 判据类型逐条标注：S5 是唯一「名字+地址」组；S1–S4/S6–S8 均为纯名字匹配；§5 两类为范围/形态判据。
