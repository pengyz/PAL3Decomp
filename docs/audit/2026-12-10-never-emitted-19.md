# never_emitted 19 条（B/C/D）逐条定谳与落地

- 生成时间：2026-12-10
- 输入：`data/status/never_emitted_triage.json`（`bucket_counts`：A29 / B11 / C6 / D2）
- 结论：**原 B11 中只有 3 条是独立函数入口（0x4867F0 / 0x4530C0 / 0x452570），其余 8 条的 VA 落在别的函数体中段或指令字节里，不是“缺条目”，而是原分桶把中段地址当成了入口。** 修正后为 **B3 / C14 / D2**。
- 落地结果：**0 条新增发射条目；1 处证据修正**（`RenderTarget` 的 0x4867F0 reason 改为二进制事实）。3 条真入口中，2 条已有方法条目、1 条已有 exclude 条目；被挡的是 plan/decomp 门，不是 structs 缺条目。卡面写域不含 `decompile_plan/`，不能强行改门。

## 0. 口径

“有独立体”只认一个判据：**VA 等于 `asm/pal3/function_identity.json` 中的函数入口地址**，并且该入口的指令能从 VA 开始解码。仅“VA 处有字节”或“落在某个函数体内”不算独立体。

- 入口/包含关系：`asm/pal3/function_identity.json` 的 `va`、`size`。
- 段归属：`objdump -h original/PAL3.exe`（`.text` VMA 0x401000，大小 0x1685D0，结束 0x5695D0）。
- 指令边界：`data/status/_disasm_cache.txt` 原文；目标落在某条指令的立即数/位移字节里时，明确写“非指令边界”。
- 门：`data/annotations/decompile_plan/entity_decisions.json` 的 `decision/reason/rule_fired`；只看不改。

## 1. 19 行门表

| # | VA | 原桶 | 有独立体? | 入口/包含函数与偏移（证据） | 没进 export/decomp 的门 | 动作 | 不落原因 |
|---|---|---|---|---|---|---|---|
| 1 | `0x0044DEF0` | B | 否 | 无入口；`0x44DEEC` 的 `call ds:0x56A14C` 占 6 字节，目标 0x44DEF0 是该指令第 4 个字节（0x56），非指令边界 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体，不能补条目 |
| 2 | `0x004B74C4` | B | 否 | 位于 `UI3DModelNode` ctor `0x4B74A0` +0x24（size 67）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 3 | `0x004DD004` | B | 否 | 位于 `CCBRoleState` `0x4DCF80` +0x84（size 889）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 4 | `0x004E99D4` | B | 否 | 位于 `CCBStageCam` `0x4E9950` +0x84（size 287）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 5 | `0x004ED514` | B | 否 | 位于 `CCBRoleState` `0x4ED250` +0x2C4（size 1069）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 6 | `0x004ED894` | B | 否 | 位于 `CCBRoleState` `0x4ED870` +0x24（size 77）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 7 | `0x004F0644` | B | 否 | 位于 `CCBRoleState` `0x4F0640` +0x4（size 116）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 8 | `0x005407B4` | B | 否 | 位于 `TextureLibDataBase` `0x5407A0` +0x14（size 311）体内 | 函数入口过滤：VA 不是入口 | 重分类 C | 无独立体 |
| 9 | `0x004867F0` | B | **是** | 入口 `0x4867F0`，size 1262；SEH 开场，`0x486C6F: c7 06 90 c5 56 00` 写 vtable `0x56C590`，`0x4868CD: e8 0e ba fb ff` 调 `UIFrameContainer` ctor `0x4422E0`，随后在 +0xC75C 起构造 UIFrameContainer 子对象、在 +0xD1C 起初始化 40×0x4A8 数组 | `structs/RenderTarget.json` 的 `0x004867f0.type=exclude`；plan `reason=COMPILER_PRODUCT`、`rule_fired=[compiler_product,type_skip]`，因此不导出/不反编译 | 保留 exclude，reason 改为二进制事实；**不新增** | 体写 vtable 0x56C590，并在 +0xC75C 构造子对象、+0xD1C 初始化 40×0x4A8 数组，远超 RenderTarget 的 `binary_size=200`；当前 owner/尺寸未定，按 RenderTarget 方法发射会错归属 |
| 10 | `0x004530C0` | B | **是** | 入口 `0x4530C0`，size 289；`4530CD: 8d 59 44`（`this+0x44` 字符串对象）、`453117: f3 a5` 复制、`4530FF: call 0x407B50` | 已有方法条目 `SceneObj._init_4530c0`；plan `decision=exclude`、`reason=declaration_only`、`skip_reason=awaiting_signature`，skip_payload 记“no_decomp 原阻塞 std::_Eos 变参 / RoleAtt 实参错位” | 保留现有条目；**不新增** | plan 门不在卡面写域；没有新的安全语义名可补，`_init_4530c0` 为历史地址后缀名，不能扩用 |
| 11 | `0x00452570` | B | **是** | 入口 `0x452570`，size 15；`452570: d9 05 b8 b1 56 00` 读 `0x56B1B8`，`452576: dc c0` 乘 2，`452578: d9 1d b8 25 dc 00` 写 `0xDC25B8`，`45257e: c3` | 已有方法条目 `UITitle_BBTY._nearby_452570`；plan `decision=exclude`、`reason=declaration_only`、`skip_reason=awaiting_signature`、`skip_payload.reason=compiler_global_init_stub` | 保留 declaration_only；**不新增** | 全局浮点初始化桩，非成员方法；两个全局量无已证语义名，不能编造语义 |
| 12 | `0x004D4A28` | C | 否 | 位于 `CEffShock` `0x4D49F0` +0x38（size 186）体内 | 函数入口过滤：VA 不是入口 | 维持 C | 无独立体 |
| 13 | `0x004E9BDD` | C | 否 | 位于 `CCBStageCam` `0x4E9A70` +0x16D（size 479）体内 | 函数入口过滤：VA 不是入口 | 维持 C | 无独立体 |
| 14 | `0x004F200B` | C | 否 | 位于 `CCBRoleState` `0x4F1FA0` +0x6B（size 803）体内 | 函数入口过滤：VA 不是入口 | 维持 C | 无独立体 |
| 15 | `0x005001F9` | C | 否 | 位于 `CCBSystem` `0x500170` +0x89（size 165）体内 | 函数入口过滤：VA 不是入口 | 维持 C | 无独立体 |
| 16 | `0x00507824` | C | 否 | 无入口；`0x50781E: c7 44 24 48 00 00 00 00`（`mov dword [esp+0x48],0`），目标 0x507824 是该 8 字节指令的第 7 个字节（立即数），非指令边界 | 函数入口过滤：VA 不是入口 | 维持 C | 无独立体 |
| 17 | `0x005AED9B` | C | 否 | VA 0x5AED9B 已超出 `.text` 结束 0x5695D0，落在 `.data`（VMA 0x580000 起）；`objdump -D` 显示 `.data+0x2ed80` 为数据 | 段过滤：不是代码段 | 维持 C | 非代码地址，不能补函数条目 |
| 18 | `0x00535120` | D | **是**（同 19） | 入口 `0x535120`，size 507；两符号同址；已有 canonical `Update`（`sig_model` 为 `BOOL thiscall(double)`），decomp `UICursor_Updatedouble_00535120.json` 存在 | 同址两符号，不产生第二个入口 | 保留 canonical；**不新增** | 同一地址只能有一个体/条目；第二个 link 符号是别名，不能立第二个方法 |
| 19 | `0x00535120` | D | **是**（同 18） | 同上 | 同上 | 同上 | 同上 |

## 2. B 桶 11 条的“门”逐条说明

### 2.1 八条 VA 中段（不是入口）

`0x44DEF0`、`0x4B74C4`、`0x4DD004`、`0x4E99D4`、`0x4ED514`、`0x4ED894`、`0x4F0644`、`0x5407B4` 全部不满足“VA == 函数入口”。`function_identity` 的包含关系如下：

```
0x0044DEF0  no entry; inside call at 0x44DEEC (ff 15 4c a1 56 00), byte offset +4
0x004B74C4  inside 0x004B74A0 UI3DModelNode ctor +0x24 size 67
0x004DD004  inside 0x004DCF80 CCBRoleState +0x84 size 889
0x004E99D4  inside 0x004E9950 CCBStageCam +0x84 size 287
0x004ED514  inside 0x004ED250 CCBRoleState +0x2C4 size 1069
0x004ED894  inside 0x004ED870 CCBRoleState +0x24 size 77
0x004F0644  inside 0x004F0640 CCBRoleState +0x4 size 116
0x005407B4  inside 0x005407A0 TextureLibDataBase +0x14 size 311
```

这八条在 export 阶段就被“只导出函数入口”过滤掉，因此没有 decomp；不是 `decompile_plan` 的 exclusion 门，也不是 structs 漏条目。

### 2.2 `0x4867F0`：有体，但不是 RenderTarget 的体

体证据（`data/status/_disasm_cache.txt`）：

```
4867f0: 6a ff                 push   0xffffffff
4867f7: 64 a1 00 00 00 00     mov    eax,fs:0x0
486809: 8b f1                 mov    esi,ecx
486817: c7 46 58 20 03 00 00  mov    DWORD PTR [esi+0x58],0x320
486c6f: c7 06 90 c5 56 00     mov    DWORD PTR [esi],0x56c590
4868cd: e8 0e ba fb ff        call   0x4422e0
```

`0x56C590` 是 RenderTarget 的 vtable 地址，说明体确实构造了一个 RenderTarget 派生/同族对象；但同一条体还在 `+0xC75C` 起构造 UIFrameContainer 子对象、在 `+0xD1C` 起初始化 40×0x4A8 数组，远大于 `RenderTarget.binary_size=200`。调用点 `0x4A45E4` 在 `EquipUI::Init` 内，先 `operator new(0x56630)` 再调用本函数，说明真实对象大小约 0x56630，不是 200。

因此：

- 体是真实的、可跑的；
- 现有 `RenderTarget::InitChildPanels` 不是这条体的正确名字/归属；
- 在 `RenderTarget.json` 里把 `type` 从 `exclude` 改成正常方法会引入同类双入口/尺寸错误；
- 卡面只允许 structs/functions，不允许改 `decompile_plan`，故本轮只把 `reason` 改成事实，不新增发射条目。

plan 原文：

```
basis: decompile_plan.json#0x004867f0（provenance 指回旧条目）
decision: exclude
reason: COMPILER_PRODUCT
rule_fired: [compiler_product, type_skip]
va: 0x004867f0
```

### 2.3 `0x4530C0`：有入口，已有条目，门在 plan

体证据：

```
4530c0: 51                    push   ecx
4530cd: 8d 59 44              lea    ebx,[ecx+0x44]
4530d7: f2 ae                 repnz scas al,BYTE PTR es:[edi]
4530ff: e8 4c 4a fb ff        call   0x407b50
453117: f3 a5                 rep movs DWORD PTR es:[edi],DWORD PTR ds:[esi]
```

入口和大小（289）都与 `function_identity` 一致；`SceneObj.json` 已有 `0x004530c0` 方法条目。plan 原文：

```
decision: exclude
reason: declaration_only
skip_reason: awaiting_signature
skip_payload.reason: no_decomp: 原阻塞=std::_Eos 变参丢失×2(已愈...) + RoleAtt::_sub_4531F0 实参错位(剩余阻塞)
```

门不是“缺 structs 条目”，而是 plan 明确声明不发射；本卡写域不含 `decompile_plan/`，不能为了消 1 条 never_emitted 去改 plan。

### 2.4 `0x452570`：有入口，是全局浮点初始化桩

```
452570: d9 05 b8 b1 56 00     fld    DWORD PTR ds:0x56b1b8
452576: dc c0                 fadd   st(0),st
452578: d9 1d b8 25 dc 00     fstp   DWORD PTR ds:[0xdc25b8]
45257e: c3                    ret
```

plan 原文：

```
decision: exclude
reason: declaration_only
skip_reason: awaiting_signature
skip_payload.reason: compiler_global_init_stub
```

体是编译器全局初始化桩，不是 `UITitle_BBTY` 的成员逻辑；两个全局量都没有已证语义名。新增成员会错误归族，新增自由函数又只能编造语义名，故不落。

## 3. C 桶 6 条：无独立体

- `0x4D4A28`：`CEffShock 0x4D49F0 +0x38`，函数体内部。
- `0x4E9BDD`：`CCBStageCam 0x4E9A70 +0x16D`，函数体内部。
- `0x4F200B`：`CCBRoleState 0x4F1FA0 +0x6B`，函数体内部。
- `0x5001F9`：`CCBSystem 0x500170 +0x89`，函数体内部。
- `0x507824`：落在 `0x50781E` 的 `mov dword [esp+0x48],0` 立即数字节上，非指令边界。
- `0x5AED9B`：`.text` 结束于 `0x5695D0`，该地址在 `.data` 段。

## 4. D 桶 2 条：同址双符号

`0x535120` 是 `UICursor` 的独立入口（size 507），两个 link 符号：

- `?Update@UICursor@@QAEHN@Z`
- `?Update@UICursor@@QAEXXZ`

`structs/UICursor.json` 当前只有一条 `0x00535120`，name=`Update`，`sig_model=BOOL thiscall(double)`；decomp 为 `UICursor_Updatedouble_00535120.json`。两个 link 符号同址，不可能各有一个独立体；保留已证 canonical，不重复建条目。

## 5. 落地与验证

### 5.1 实际落地

| 文件 | 改动 | 性质 |
|---|---|---|
| `data/annotations/structs/RenderTarget.json` | `0x004867f0.reason` 从“compiler-generated ctor/dtor/thunk”改为“体写 vtable 0x56C590、初始化 +0xD1C 子对象、超出 binary_size=200，owner/尺寸未定，不能按 RenderTarget 发射” | 证据修正，不改变 `type=exclude`，不新增发射条目 |

`data/annotations/functions.json` 未改；`data/annotations/structs/` 其余文件未改。

### 5.2 check

改动前（2026-12-10 05:42）：

```
0 new errors, 8 warnings — PASS
```

改动后（2026-12-10 05:48）：

```
0 new errors, 8 warnings — PASS
```

### 5.3 工作树

```
git status --short --
```

本卡只应出现：

```
M data/annotations/structs/RenderTarget.json
?? docs/audit/2026-12-10-never-emitted-19.md
```

`thirdparty/*` 的 `m` 是子模块既有状态，不属于本卡。

## 6. 复跑命令

```bash
# 入口/包含关系
python3 - <<'PY'
import json
rows=json.load(open('asm/pal3/function_identity.json'))['rows']
rows=sorted(rows,key=lambda x:int(x['va'],16))
targets=[0x44def0,0x4b74c4,0x4dd004,0x4e99d4,0x4ed514,0x4ed894,0x4f0644,0x5407b4,
         0x4867f0,0x4530c0,0x452570,0x4d4a28,0x4e9bdd,0x4f200b,0x5001f9,
         0x507824,0x5aed9b,0x535120]
for va in targets:
 exact=[x for x in rows if int(x['va'],16)==va]
 prev=max([x for x in rows if int(x['va'],16)<=va],key=lambda x:int(x['va'],16),default=None)
 print(hex(va),'exact',bool(exact),'prev',prev['va'] if prev else None,
       'delta',va-int(prev['va'],16) if prev else None,
       'size',prev.get('size') if prev else None)
PY

# 0x4867f0 体
sed -n '171014,171120p' data/status/_disasm_cache.txt

# .text 边界
objdump -h original/PAL3.exe | sed -n '1,8p'

# 改后 check
python3 pipeline/cli.py check 2>&1 | grep -E 'new errors|frozen|PASS|FAIL'
```
