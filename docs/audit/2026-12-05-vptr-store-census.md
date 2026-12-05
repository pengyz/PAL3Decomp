# vptr 写缺失全量普查（真值有、我方无）

生成时间：2026-12-05 07:55（本机）
范围：`data/status/asm_truth/*.json` 17 个单元 914 个函数；生成侧 = 用 VC6 现编这 17 个单元的 `.cod`（12 个单元可编，231 个函数按 mangled 对上）。
只读普查；除本 doc 与 `data/status/vptr_store_census/census.json` 外零改动。

## 0. 口径

真值 vptr 写判定：一条指令的机器码满足

```text
^c7(00|01|02|03|06|07)([0-9a-f]{8})$
```

即 `mov dword ptr [reg], imm32`，且 imm32（小端解码）落在 vtable 段 `0x00550000..0x00590000`。

样本（RenderTarget::ResetHorizontal）：

```text
0x004BE8D8  C70610F55600  mov dword ptr [esi], 0x56F510
```

生成侧判定：COD 中函数体内出现 `mov DWORD PTR [reg], OFFSET FLAT:...`（重定位未解析，立即数为 0），同样限定前 12 条指令。

计数（真值 914，原始行不去重；按 address 去重只在单独一行说明）：

| 口径 | 函数数 |
|---|---:|
| 函数体内任意位置有 vptr 写 | 49 |
| 同上按 address 去重 | 48 |
| **第一条**指令就是 vptr 写 | 1（RoleSystem::RoleSystem 0x00420290，7B） |
| 前 12 条指令内有 vptr 写 | 25 |

> 说明：构造函数通常先 `push esi / mov esi,ecx / call 基类ctor`，vptr 写落在第 3–5 条；只按“第一条”会漏掉绝大多数真实缺失，所以主口径用前 12 条，“第一条”单列。
>
> 914 是 17 个 truth 文件的原始函数行；其中 30 个符号在多个 truth 文件重复出现（同符号同地址），按 mangled 建索引去重后是 884，生成侧映射与缺失判定用去重口径。49/25/1 都按原始行报，48 是其中按 address 再去重一行的结果。

## 1. 与生成侧比对

12 个可编单元、234 个函数能按 mangled 对上；其中真值前 12 条有 vptr 写的 20 个，生成侧同窗口没有 vptr 写的 **6 个**：

| 单元 | 函数数 | 字节 |
|---|---:|---:|
| `pal3/src/Render/RenderTarget.cpp` | 5 | 156 |
| `pal3/src/UI/UIListBox.cpp` | 1 | 123 |
| **合计** | **6** | **279** |

命中函数总字节（checklist1）：任意位置命中 49 个共 **11,968 B**；按 address 去重 48 个共 **11,936 B**；前 12 条命中 25 个共 **3,045 B**。

6 个函数：

| 地址 | 符号 | 字节 | 单元 |
|---|---|---:|---|
| 0x004BC7B0 | `?UpdateTimeStep@RenderTarget@@QAEXXZ` | 41 | Render/RenderTarget.cpp |
| 0x004BE8D0 | `?ResetHorizontal@RenderTarget@@QAEHXZ` | 32 | Render/RenderTarget.cpp |
| 0x004BEA60 | `?ResetVertical@RenderTarget@@QAEPAV1@XZ` | 29 | Render/RenderTarget.cpp |
| 0x004BEBB0 | `?ResetVertical2@RenderTarget@@QAEPAV1@XZ` | 29 | Render/RenderTarget.cpp |
| 0x004BED00 | `?ResetBase@RenderTarget@@QAEPAV1@XZ` | 25 | Render/RenderTarget.cpp |
| 0x00451900 | `?DestroyContent@UIListBox@@QAEXXZ` | 123 | UI/UIListBox.cpp |

未对上的 680 个函数：所在单元在本次现编中失败或不在 `s4_baseline.rows` 的 file 映射内（CCBStage/PalScript 等）。它们不进入“缺失”分子，避免把编译失败当缺失。

## 2. 三个抽样三段对照

### 2.1 RenderTarget::ResetHorizontal 0x004BE8D0（32B）

真值：

```text
0x004BE8D0 56             push esi
0x004BE8D1 8BF1           mov esi,ecx
0x004BE8D3 E838F6FFFF     call 0x004BDF10        ; ScreenEffect::ScreenEffect
0x004BE8D8 C70610F55600   mov [esi],0x56F510     ; vptr
0x004BE8DE C7460C00002040 mov [esi+0xC],0x40200000
0x004BE8E5 C7461801000000 mov [esi+0x18],1
0x004BE8EC 8BC6           mov eax,esi
```

decomp（`asm/pal3/decomp/RenderTarget_ResetHorizontalvoid_004be8d0.json:6`）：

```c
ScreenEffect::ScreenEffect((ScreenEffect *)this);
this->m_nRenderY = 1075838976;
this->m_nHalfWidth = 1;
return (int)this;
```

生成（`pal3/src/Render/RenderTarget.cpp:2279-2285`）：同上，无 `this->m_iMode = ...`。

当前 IDB（idalib 重解 0x004BE8D0）：

```c
ScreenEffect::ScreenEffect((ScreenEffect *)this);
this->m_iMode = (signed __int32)&off_56F510;
this->m_nRenderY = 1075838976;
this->m_nHalfWidth = 1;
return (int)this;
```

### 2.2 RenderTarget::UpdateTimeStep 0x004BC7B0（41B）

真值（前 8 条）：

```text
0x004BC7B0 85C9           test ecx,ecx
0x004BC7B2 C701A0F45600   mov [ecx],0x56F4A0      ; vptr（空对象检查之后）
0x004BC7B8 7405           je 0x004BC7BF
0x004BC7BA 8D4104         lea eax,[ecx+4]
0x004BC7BD EB02           jmp 0x004BC7C1
0x004BC7BF 33C0           xor eax,eax
0x004BC7C1 68C0A34B00     push 0x004BA3C0
0x004BC7C6 6A04           push 4
```

decomp（`asm/pal3/decomp/RenderTarget_UpdateTimeStepvoid_004bc7b0.json:3`）：

```c
void __thiscall RenderTarget::UpdateTimeStep(RenderTarget *this)
{
  ;
}
```

生成（`pal3/src/Render/RenderTarget.cpp:1634-1637`）：`{ ; }`。

当前 IDB（idalib 重解 0x004BC7B0）：

```c
this->m_iMode = (signed __int32)&off_56F4A0;
if ( this ) p_m_Texture = &this->m_Texture; else p_m_Texture = 0;
`eh vector destructor iterator'((char *)p_m_Texture + 234396, 0x7D58u, 4, ...);
```

### 2.3 UIListBox::DestroyContent 0x00451900（123B）

真值（前 14 条）：

```text
0x00451900 6AFF           push -1
0x00451902 68AA0B5600     push 0x00560BAA
0x00451907 64A100000000   mov eax,fs:0
0x0045190D 50             push eax
0x0045190E 64892500000000 mov fs:0,esp
0x00451915 51             push ecx
0x00451916 56             push esi
0x00451917 8BF1           mov esi,ecx
0x00451919 57             push edi
0x0045191A 89742408       mov [esp+8],esi
0x0045191E 8D7E48         lea edi,[esi+0x48]
0x00451921 C70678B15600   mov [esi],0x56B178      ; vptr 1
0x00451927 C7076CB15600   mov [edi],0x56B16C      ; vptr 2（this+0x48）
0x0045192D 8D8E10050000   lea ecx,[esi+0x510]
```

decomp（`asm/pal3/decomp/UIListBox_DestroyContentvoid_00451900.json:3`）：

```c
void __thiscall UIListBox::DestroyContent(UIListBox *this)
{
  UITextArea_Destroy();
  sub_43E120((UIListBox *)((char *)this + 88));
  UIFrameWnd::BBB0((UIFrameWnd *)this);
}
```

生成（`pal3/src/UI/UIListBox.cpp:1356-1361`）：同上三条调用，无两条 vptr 写。

当前 IDB（idalib 重解 0x00451900）：

```c
v2 = this + 1;
*(_DWORD *)&this->UIWnd = off_56B178;
*(_DWORD *)&this[1].UIWnd = &off_56B16C;
UITextArea_Destroy();
sub_43E120((UIListBox *)((char *)this + 88));
...
```

## 3. 层归因

**层 = 导出（decomp 快照）层，不是剥离、不是注解类型、不是 codegen 主动删除。**

- 三个函数的当前 IDB 反编译都已有 vptr 行（上节第二段），说明 Hex-Rays 能力足够；
- 落盘 `asm/pal3/decomp/*.json` 却是旧结果（mtime 06:03:13/14，晚于 IDB 06:01，却无 vptr 行）；
- 生成 cpp 逐字复刻这些旧 JSON 的空体/少行，说明 codegen 只是消费了旧输入；
- 导出器在 `pipeline/ida/export_full.py:65-66` 用 `PAL3_EXPORT_NO_REFRESH` 控制是否刷新 Hex-Rays 缓存；`:697-700` 只有 `FORCE_REFRESH` 为真才 `mark_cfunc_dirty(ea)` 再 `decompile`；
- `pipeline/cli.py:405` 的 fast export 会主动设置 `PAL3_EXPORT_NO_REFRESH=1`。只要走这条路径（或环境残留该变量），已缓存的旧 cfunc 就会原样写回 JSON，注解变更也不会触发重解。
- 因此修复点是导出器的刷新策略，不是注解重写、也不是 codegen 规则。若必须在「剥离 / 注解 / codegen」三选一里落格：属于 **codegen 的上游输入（导出快照）层**；codegen 自身没有做删行规则，注解类型也不是原因。

补充：`DestroyContent` 的当前 IDB 还多出最后一条 `*(_DWORD *)&(this != 0 ? v2 : 0)->UIWnd = &stru_56A9BC...`，与真值尾部写第二 vptr 的形态一致，进一步说明旧 JSON 是过期快照。

## 4. 修复提案

1. **导出层刷新（首选）**：`pipeline/ida/export_full.py:697` 之前，对“注解自上次导出后变更过的函数”或本轮 `apply_annotations` 写过的函数无条件 `mark_cfunc_dirty(ea)`；不要把“fast”路径的 `PAL3_EXPORT_NO_REFRESH=1` 用于 `apply+export` 一体流程。
   - 预期：上述 6 个函数 JSON 重新出现 `this->m_iMode = (signed __int32)&off_56X` / `*(_DWORD*)&this->UIWnd = ...`，codegen 恢复 `mov dword ptr [esi],0x56F510`、`mov [esi],0x56B178` 等序列。
2. **导出后差分门禁（防回归）**：导出结束按真值或按“IDB 反编译含 `mov [this],table` 而 JSON 无”列告警，只报告不改文件；避免下一次又静默使用旧 JSON。
3. **若刷新成本不可接受**：至少对本卡列的 6 个函数做定点 `mark_cfunc_dirty`（地址表已给），重导后重跑 codegen；不要用改注解类型或改 codegen 去“补”vptr 行。

## 5. 复跑命令

```bash
# 真值侧
python3 - <<'PY'
import json,glob,re
VT=re.compile(r'^c7(00|01|02|03|06|07)([0-9a-f]{8})$')
def v(ins):
 m=VT.match(ins['bytes'].lower())
 return bool(m) and 0x550000<=int.from_bytes(bytes.fromhex(m.group(2)),'little')<0x590000
print(sum(any(v(x) for x in f['instructions'][:12]) for p in glob.glob('data/status/asm_truth/*.json') for f in json.load(open(p))['functions']))
PY
# 生成侧：现编 truth 涉及单元到 .cod，按 >> 函数块检查 'OFFSET FLAT:' 与 '[' 同现
# 本卡脚本：/tmp（未入库，命令见 §0）
```

## 6. 只读声明与 git status

```text
$ git status --porcelain
 M data/status/adjudication_queue.json
 M data/status/pal3_registry.jsonl
 M data/status/s4_baseline.json
 M data/status/s4_diff_detail.json
 M data/status/s4_l1_identity_cur.json
 M pipeline/gen/stages/stage5_fixup.py
 M thirdparty/ghidra-mcp
 M thirdparty/pal3-redivivus
?? data/status/c2065_c2059_triage.json
?? data/status/vptr_store_census/
?? docs/audit/2026-12-05-c2065-c2059-triage.md
?? docs/audit/2026-12-05-vptr-store-census.md
?? tests/test_c2664_batch.py
```

本卡新增只有 `docs/audit/2026-12-05-vptr-store-census.md` 和 `data/status/vptr_store_census/`；其余 M/?? 是他人或前卡在途改动。
