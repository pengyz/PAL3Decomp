# 身份错误正名：CCBCamControl / ObjectCamera 的四条「假析构器」与 g_CCBCamControlData 尺寸

- 卡片：#222（承接 #219 身份正名 + #220 globals 尺寸；#215 原卡 `writeScopes=[]` 无法落地，Human 2026-11-30 20:19 授权由洞渊直接落地）
- 日期：2026-11-30
- 结论：四条被标成 `~类名` + `flags:["dtor"]` 的函数**都不是析构器**，是全局初始化器（两条本体）与其 5 字节 `jmp` 跳板（两条桩）；`g_CCBCamControlData` 的 1 字节类型盖不住其被写入的范围，改为 `unsigned char[0x620]`。

## 1. 指令级证据

反汇编来源：`data/status/_disasm_cache.txt`。

### 1.1 CCBCamControl 组

| VA | 行号 | 指令 | 判读 |
|---|---|---|---|
| `0x005081C0` | 342277-342281 | `fld ds:0x56FD88; fadd st,st; fstp ds:0x17AB518; ret` | 同类初始化器（对照） |
| `0x005081D0` | 342282 | `e9 0b 00 00 00  jmp 0x005081E0` + 11B NOP | 5 字节跳板 |
| `0x005081E0` | 342294-342306 | `mov eax,ds:0x56FD8C` / `mov ecx,ds:0x56FD90` / `mov edx,ds:0x56FD94` / `add eax,0x77` / `mov ds:0x17AB524,eax` / `mov eax,ds:0x56FD98` / `add ?,0x6B`×3 / `mov ds:0x17AB528,ecx` / `mov ds:0x17AB52C,edx` / `mov ds:0x17AB530,eax` / `ret` | 读常量池 → 写全局 |

### 1.2 ObjectCamera 组

| VA | 行号 | 指令 | 判读 |
|---|---|---|---|
| `0x0047C560` | 158584-158587 | `mov eax,ds:0x56B86C; mov ds:0xDE4A04,eax; ret` | 同类初始化器（对照） |
| `0x0047C570` | 158592 | `jmp 0x0047C580` + 11B NOP | 5 字节跳板 |
| `0x0047C580` | 158604-158608 | `fld ds:0x56B86C; fadd st,st; fstp ds:0xDE4A00; ret` | 浮点常量初始化 |

## 2. 「不是析构器」的三条判据

1. **无 `this` 访问**：全程没有 `[ecx]` / `[ecx+N]` 形式的对象取址读；`0x5081E0` 里的 `ecx`、`edx` 只是常量暂存（`mov ecx,ds:0x56FD90` 先读后写）。
2. **无 vptr 写入**：没有任何 `mov [reg], offset stru_XXXX` 形态，即不存在「析构器先把 vptr 改回基类」的标准第一步。
3. **无 `operator delete`**：四条体里**没有任何 `call`**，因此不可能是 deleting destructor，也不可能是带成员释放的完整析构。

原注解的判据是「callee 名形 `??1`/`??_G` 前缀 ⇒ 真析构」，该依据来自 `source` 里的历史记录（`_scalar_dtor_81D0`）；**函数体证据推翻名形证据**（CLAUDE.md「函数体=核心证据，调用点上下文=补充，冲突时大概率语义名错」）。

两条本体写入的偏移算术：
```
0x017AB518 - 0x0179F64?  概算见下：
0x017AB524 - 0x017AAF64 = 0x5C0
0x017AB584 - 0x017AAF64 = 0x620   （下一全局 dword_17AB584 的起点）
```
即 `InitGlobal_CCBCamControlData` 写 `g_CCBCamControlData` 的 `+0x5B4..+0x5C0`。

## 3. 改前 / 改后（注解条目）

### 3.1 `data/annotations/structs/CCBCamControl.json`

```
改前  0x005081d0  name="~CCBCamControl"  flags=["dtor"]  source="...语义实为真析构...A 级改名 _scalar_dtor_81D0"
改后  0x005081d0  name="InitGlobal_CCBCamControlData_thunk"  flags=[]  cc=cdecl
      0x005081e0  name="InitGlobal_CCBCamControlData"        flags=[]  cc=cdecl
```

（`0x005081e0` 改前同样为 `~CCBCamControl` / `flags=["dtor"]`。）

### 3.2 `data/annotations/structs/ObjectCamera.json`

```
改前  0x0047c570  name="~ObjectCamera"  flags=["dtor"]
改后  0x0047c570  name="InitGlobal_DE4A00_thunk"   flags=[]  cc=cdecl
      0x0047c580  name="InitGlobal_DE4A00"         flags=[]  cc=cdecl
```

### 3.3 为什么桩用 `_thunk` 后缀而不是 `flags:["compiler_thunk"]`

`data/annotations/annotation_schema.json` 的 `flags_vocabulary` 只有
`dtor / ctor / override / static / const / pure_virtual / deleting`；
写入词表外的 `compiler_thunk` 会触发 `N16:flags 词表外`（沙箱实测 4 条新增）。
因此按仓内 44 条同类 thunk 的既有做法：**名字加 `_thunk` 后缀 + `flags: []` + `name_note` 承载性质**。

### 3.4 plan 侧为什么不动

`data/annotations/decompile_plan/entity_decisions.json` 对 `0x005081d0` / `0x0047c570` 记
`decision=exclude`、`reason="declaration_only"`、`provenance="structs.methods:<Cls>#<va>"`。

- `reason` 的取值是迁移期沿用旧字段名的历史文案，实际语义是「编译器产物」；
- `provenance` 指向同一 VA，改名后仍可对上；
- 本卡**不改 plan**（那是 #212 的写域），plan 的 `reason` 措辞归「plan 理由归一化」另卡。

## 4. globals 尺寸：`g_CCBCamControlData`

```
改前  "type": "unsigned char"
改后  "type": "unsigned char[0x620]"
```

依据：
1. 上界由**下一全局**反推：`dword_17AB584@0x017AB584` 的起点减本全局起点，`0x620`；
2. 初始化器写 `+0x5B4..+0x5C0`（见 §1.1），现存调用点另写 `+0x5C0/+0x5C8/+0x5E0/+0x5E8`（四次 QWORD，最大到 `+0x5EF`）；
3. 现有调用点写法均为 `*((_QWORD *)&g_CCBCamControlData + n)`（显式 cast），在 `pal3/src` 共 12 处，均落在 `0x620` 内。

## 5. 验证

```
# 注解侧
python3 -c "import json;d=json.load(open('data/annotations/globals.json'));print(d['0x017aaf64']['type'])"
  → unsigned char[0x620]

# 门禁（20:26，globals 改后）
python3 pipeline/check_annotations.py | tail -1
  → 0 new errors + 22 frozen(advisory), 114 warnings — PASS

# 改动面
git status --porcelain | grep -E "CCBCamControl.json|ObjectCamera.json|globals.json|identity-errors"

# codegen 侧（22:00，树修复后单跑全链：apply→export rc=0 → codegen rc=0 → probe）
grep -n "g_CCBCamControlData" pal3/src/globals.cpp pal3/src/globals.h
  → pal3/src/globals.cpp:2725:unsigned __int8 g_CCBCamControlData[1568] = {0};
  → pal3/src/globals.h:2126:extern unsigned __int8 g_CCBCamControlData[1568]; // 0x17aaf64
     （1568 = 0x620；改前两行均为无下标的标量声明，.cpp 为 `unsigned __int8 g_CCBCamControlData = {0};`）

python3 pipeline/cli.py probe all   # PROBE=1（fail_own 79，非本卡引起）
  → S1 headers: 743/766 ok  (74s)
  → S2 cpp: 155/234 ok | own-fail 79 | imported-only 0  (29s)
  → 总错误 806（probe_census.json）
```

> 说明：`codegen all` 不消费注解里的 globals 类型，必须先 `apply→export` 刷新 `asm/pal3/*.json`（本次 21:55 完成），否则 `globals.cpp` 保持旧声明——这一点在 20:31 首版验证时踩过。

## 6. 已知边界（未在本卡完成）

- **`codegen all` 后的 `globals.cpp`/`.h` 行与 `probe` 三数已于 22:00 补齐（见 §5）**：原阻塞的树 P0 由 #223 修复（`free_functions.h` 439→16、`class IID`→0、`imported_only 188→0`），全链 `apply→export→codegen→probe` 实跑通过。
- `flt_DE4A00` 的地址后缀名、`0x00DE4A04` 未登记、`0x44C070` 写 `+0x334` 段的归属，均归后续正名卡。

## 7. globals 尺寸（#220）：`g_CCBCamControlData` = `unsigned char[0x620]`

- **注解回读**：`data/annotations/globals.json:0x017aaf64.type` = `unsigned char[0x620]`（python 读回原文，非 grep 片段）；`source` 记了上界推导与两处初始化段（`+0x5B4..+0x5C0`、`+0x334`）。
- **发射行（改前 → 改后）**：
  ```
  - unsigned __int8 g_CCBCamControlData = {0};          # 改前（1 字节）
  + unsigned __int8 g_CCBCamControlData[1568] = {0};    # 改后（1568 = 0x620）
  ```
  改前取自 22:00 之前的树快照（`/tmp/c217/globals_before.cpp:2725`），改后取自 22:00 `codegen all` 产物（`pal3/src/globals.cpp:2725`）。
- **check**：`0 new errors + 22 frozen(advisory), 113 warnings — PASS`。
- **probe（22:00 全链，与 #212 交付同树）**：`units 234 / ok 155 / fail_own 79 / fail_imported_only 0 / 总错误 806`；对照 #223 交付 `153/81/805` 为 +2 ok、−2 fail_own、+1 错（来自 21:55 的 `apply→export` 刷新语料，非本行尺寸改动）。
- **git status 说明**：`data/annotations/` 下仍是多人并发的 92 个 `M`（与 #219/#222/#223 同树），本卡只新增 `globals.json` 的 1 条 type/source 修改，未触碰其他文件。
